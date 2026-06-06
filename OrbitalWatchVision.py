import cv2
import json
import time
import math
import numpy as np
from datetime import datetime


BRIGHT_LIMIT = 180
MIN_AREA = 12
MAX_AREA = 2500
RISK_DISTANCE = 90
DATA_FILE = "orbitalwatch_detections.json"

TRACK_DISTANCE = 85
TRACK_TTL = 45

SATELLITE_LABEL = 0
DEBRIS_LABEL = 1

LABELS = {
    SATELLITE_LABEL: "Satelite",
    DEBRIS_LABEL: "Lixo Espacial"
}


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def create_model():
    rng = np.random.default_rng(42)

    data = []
    labels = []

    for _ in range(120):
        area = rng.uniform(120, 900)
        ratio = rng.uniform(1.6, 4.5)
        circularity = rng.uniform(0.15, 0.55)
        speed = rng.uniform(2, 14)

        data.append([area / 1000, ratio / 5, circularity, speed / 20])
        labels.append(SATELLITE_LABEL)

    for _ in range(120):
        area = rng.uniform(15, 220)
        ratio = rng.uniform(0.6, 1.7)
        circularity = rng.uniform(0.45, 1.0)
        speed = rng.uniform(1, 18)

        data.append([area / 1000, ratio / 5, circularity, speed / 20])
        labels.append(DEBRIS_LABEL)

    model = cv2.ml.KNearest_create()
    model.train(
        np.array(data, dtype=np.float32),
        cv2.ml.ROW_SAMPLE,
        np.array(labels, dtype=np.int32)
    )

    return model


def classify_object(model, area, ratio, circularity, speed):
    sample = np.array(
        [[area / 1000, ratio / 5, circularity, speed / 20]],
        dtype=np.float32
    )

    _, result, _, _ = model.findNearest(sample, 5)
    return int(result[0][0])


def load_data():
    base = {
        "total_detectado": 0,
        "satelites": 0,
        "lixo_espacial": 0,
        "alertas": 0,
        "historico": []
    }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        for key, value in base.items():
            data.setdefault(key, value)

        return data

    except FileNotFoundError:
        return base

    except json.JSONDecodeError:
        return base


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def detect_objects(frame, previous_positions, model):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 0)

    _, mask = cv2.threshold(blur, BRIGHT_LIMIT, 255, cv2.THRESH_BINARY)

    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    close_kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, close_kernel, iterations=2)

    mask = cv2.dilate(mask, kernel, iterations=1)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    objects = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if area < MIN_AREA or area > MAX_AREA:
            continue

        x, y, w, h = cv2.boundingRect(contour)

        if w == 0 or h == 0:
            continue

        perimeter = cv2.arcLength(contour, True)

        if perimeter == 0:
            continue

        cx = x + w // 2
        cy = y + h // 2

        ratio = max(w, h) / max(1, min(w, h))
        circularity = 4 * math.pi * area / (perimeter * perimeter)

        speed = 0

        for last in previous_positions:
            dist = distance((cx, cy), last)

            if dist < 80:
                speed = dist
                break

        label = classify_object(model, area, ratio, circularity, speed)

        objects.append({
            "id": None,
            "new": False,
            "x": x,
            "y": y,
            "w": w,
            "h": h,
            "cx": cx,
            "cy": cy,
            "area": area,
            "ratio": ratio,
            "circularity": circularity,
            "speed": speed,
            "label": label,
            "type": LABELS[label]
        })

    return objects, mask


def update_tracks(objects, tracks, next_track_id):
    used_tracks = set()
    new_objects = []

    for obj in objects:
        best_id = None
        best_distance = TRACK_DISTANCE

        for track_id, track in tracks.items():
            if track_id in used_tracks:
                continue

            dist = distance((obj["cx"], obj["cy"]), (track["cx"], track["cy"]))

            if dist < best_distance:
                best_distance = dist
                best_id = track_id

        if best_id is not None:
            track = tracks[best_id]

            track["cx"] = obj["cx"]
            track["cy"] = obj["cy"]
            track["x"] = obj["x"]
            track["y"] = obj["y"]
            track["w"] = obj["w"]
            track["h"] = obj["h"]
            track["area"] = obj["area"]
            track["lost"] = 0

            obj["id"] = best_id
            obj["label"] = track["label"]
            obj["type"] = LABELS[track["label"]]
            obj["new"] = False

            used_tracks.add(best_id)

        else:
            obj["id"] = next_track_id
            obj["new"] = True

            tracks[next_track_id] = {
                "id": next_track_id,
                "cx": obj["cx"],
                "cy": obj["cy"],
                "x": obj["x"],
                "y": obj["y"],
                "w": obj["w"],
                "h": obj["h"],
                "area": obj["area"],
                "label": obj["label"],
                "lost": 0
            }

            used_tracks.add(next_track_id)
            new_objects.append(obj)

            next_track_id += 1

    for track_id in list(tracks.keys()):
        if track_id not in used_tracks:
            tracks[track_id]["lost"] += 1

            if tracks[track_id]["lost"] > TRACK_TTL:
                del tracks[track_id]

    return objects, tracks, next_track_id, new_objects


def check_risk(objects):
    risks = []

    for i in range(len(objects)):
        for j in range(i + 1, len(objects)):
            p1 = (objects[i]["cx"], objects[i]["cy"])
            p2 = (objects[j]["cx"], objects[j]["cy"])

            dist = distance(p1, p2)

            if dist <= RISK_DISTANCE:
                risks.append((i, j, dist))

    return risks


def draw_objects(frame, objects, risks):
    risk_indexes = set()

    for i, j, _ in risks:
        risk_indexes.add(i)
        risk_indexes.add(j)

    for index, obj in enumerate(objects):
        x = obj["x"]
        y = obj["y"]
        w = obj["w"]
        h = obj["h"]

        color = (0, 255, 255)

        if obj["label"] == DEBRIS_LABEL:
            color = (0, 140, 255)

        if index in risk_indexes:
            color = (0, 0, 255)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

        text = f"ID {obj['id']} - {obj['type']}"

        if obj["new"]:
            text = f"Novo {text}"

        cv2.putText(
            frame,
            text,
            (x, max(25, y - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2
        )

        cv2.circle(frame, (obj["cx"], obj["cy"]), 4, color, -1)

    for i, j, _ in risks:
        p1 = (objects[i]["cx"], objects[i]["cy"])
        p2 = (objects[j]["cx"], objects[j]["cy"])

        cv2.line(frame, p1, p2, (0, 0, 255), 2)


def draw_dashboard(frame, objects, risks, data, new_objects):
    satellites = sum(1 for obj in objects if obj["label"] == SATELLITE_LABEL)
    debris = sum(1 for obj in objects if obj["label"] == DEBRIS_LABEL)

    alert = len(risks) > 0

    if alert:
        status = "ALERTA: RISCO DE APROXIMACAO"
        status_color = (0, 0, 255)
    else:
        status = "Orbita monitorada"
        status_color = (0, 180, 0)

    cv2.rectangle(frame, (10, 10), (700, 205), (0, 0, 0), -1)

    cv2.putText(
        frame,
        "OrbitalWatch Vision",
        (25, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        status,
        (25, 82),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        status_color,
        2
    )

    cv2.putText(
        frame,
        f"Objetos no frame: {len(objects)} | Novos: {len(new_objects)}",
        (25, 115),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Satelites: {satellites} | Lixo espacial: {debris}",
        (25, 145),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Total unico: {data['total_detectado']} | Alertas: {data['alertas']}",
        (25, 175),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (200, 200, 200),
        2
    )


def update_data(data, objects, risks, new_objects):
    satellites_frame = sum(1 for obj in objects if obj["label"] == SATELLITE_LABEL)
    debris_frame = sum(1 for obj in objects if obj["label"] == DEBRIS_LABEL)

    new_satellites = sum(1 for obj in new_objects if obj["label"] == SATELLITE_LABEL)
    new_debris = sum(1 for obj in new_objects if obj["label"] == DEBRIS_LABEL)

    data["total_detectado"] += len(new_objects)
    data["satelites"] += new_satellites
    data["lixo_espacial"] += new_debris

    if risks:
        data["alertas"] += 1

    data["historico"].append({
        "momento": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "objetos_no_frame": len(objects),
        "novos_objetos": len(new_objects),
        "satelites": satellites_frame,
        "lixo_espacial": debris_frame,
        "satelites_novos": new_satellites,
        "lixo_espacial_novo": new_debris,
        "risco_detectado": len(risks) > 0
    })

    if len(data["historico"]) > 100:
        data["historico"] = data["historico"][-100:]

    return data


def main():
    model = create_model()
    data = load_data()

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Erro ao abrir a webcam.")
        return

    tracks = {}
    next_track_id = 1
    last_save = time.time()
    last_new_objects = []

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        frame = cv2.flip(frame, 1)

        previous_positions = [
            (track["cx"], track["cy"])
            for track in tracks.values()
            if track["lost"] == 0
        ]

        objects, mask = detect_objects(frame, previous_positions, model)
        objects, tracks, next_track_id, new_objects = update_tracks(
            objects,
            tracks,
            next_track_id
        )

        risks = check_risk(objects)

        if new_objects:
            last_new_objects = new_objects
        else:
            last_new_objects = []

        now = time.time()

        if now - last_save >= 1:
            data = update_data(data, objects, risks, new_objects)
            save_data(data)
            last_save = now

        draw_objects(frame, objects, risks)
        draw_dashboard(frame, objects, risks, data, last_new_objects)

        cv2.putText(
            frame,
            "Pressione Q para sair",
            (20, frame.shape[0] - 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        cv2.imshow("OrbitalWatch Vision", frame)
        cv2.imshow("Mascara de Deteccao", mask)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    save_data(data)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()