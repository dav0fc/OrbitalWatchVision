from flask import Flask, jsonify, render_template_string
import json
import os
import logging


DATA_FILE = "orbitalwatch_detections.json"

app = Flask(__name__, static_folder=".", static_url_path="")

logging.getLogger("werkzeug").setLevel(logging.ERROR)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "total_detectado": 0,
            "satelites": 0,
            "lixo_espacial": 0,
            "alertas": 0,
            "historico": []
        }

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


@app.route("/api/status")
def api_status():
    data = load_data()
    return jsonify(data)


@app.route("/")
def dashboard():
    data = load_data()

    total = data.get("total_detectado", 0)
    satellites = data.get("satelites", 0)
    debris = data.get("lixo_espacial", 0)
    alerts = data.get("alertas", 0)

    history = data.get("historico", [])[-10:]
    history = list(reversed(history))

    if total > 0:
        satellites_percent = round((satellites / total) * 100, 1)
        debris_percent = round((debris / total) * 100, 1)
    else:
        satellites_percent = 0
        debris_percent = 0

    html = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta http-equiv="refresh" content="3">
        <title>OrbitalWatch Vision</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                font-family: "Trebuchet MS", "Segoe UI", Verdana, Arial, sans-serif;
                background:
                    radial-gradient(circle at top left, rgba(240, 165, 0, 0.22), transparent 34%),
                    radial-gradient(circle at top right, rgba(228, 88, 38, 0.22), transparent 30%),
                    linear-gradient(135deg, #1B1A17 0%, #25231f 55%, #1B1A17 100%);
                color: #E6D5B8;
                min-height: 100vh;
            }

            .hero {
                min-height: 360px;
                padding: 48px 24px;
                display: flex;
                align-items: center;
                justify-content: center;
                background:
                    linear-gradient(rgba(27, 26, 23, 0.15), rgba(27, 26, 23, 0.85)),
                    radial-gradient(circle at 50% 15%, rgba(240, 165, 0, 0.35), transparent 35%),
                    linear-gradient(135deg, #E45826, #F0A500);
                position: relative;
                overflow: hidden;
            }

            .hero::before {
                content: "";
                position: absolute;
                width: 520px;
                height: 520px;
                border-radius: 50%;
                background:
                    radial-gradient(circle, rgba(230, 213, 184, 0.55), rgba(240, 165, 0, 0.18), transparent 68%);
                top: -220px;
                right: -120px;
                filter: blur(2px);
            }

            .hero::after {
                content: "";
                position: absolute;
                width: 360px;
                height: 360px;
                border-radius: 50%;
                background:
                    radial-gradient(circle, rgba(230, 213, 184, 0.32), rgba(228, 88, 38, 0.16), transparent 70%);
                bottom: -170px;
                left: -90px;
            }

            .hero-glass {
                width: min(980px, 100%);
                padding: 46px;
                text-align: center;
                border-radius: 32px;
                background: rgba(230, 213, 184, 0.16);
                border: 1px solid rgba(230, 213, 184, 0.32);
                box-shadow:
                    inset 0 1px 0 rgba(255, 255, 255, 0.28),
                    0 24px 70px rgba(0, 0, 0, 0.35);
                backdrop-filter: blur(10px);
                position: relative;
                z-index: 1;
            }

            .tag {
                display: inline-block;
                margin: 0 0 12px;
                padding: 8px 18px;
                border-radius: 999px;
                background: rgba(27, 26, 23, 0.65);
                color: #F0A500;
                font-weight: bold;
                letter-spacing: 1px;
                text-transform: uppercase;
                font-size: 13px;
            }

            h1 {
                margin: 0;
                font-size: clamp(42px, 7vw, 76px);
                color: #fff3dc;
                text-shadow: 0 5px 20px rgba(0, 0, 0, 0.45);
            }

            .hero p {
                max-width: 760px;
                margin: 18px auto 0;
                font-size: 19px;
                line-height: 1.6;
                color: #fff8eb;
            }

            main {
                width: min(1180px, calc(100% - 36px));
                margin: 0 auto;
            }

            .section {
                margin: 34px 0;
                padding: 34px;
                border-radius: 28px;
                background:
                    linear-gradient(145deg, rgba(230, 213, 184, 0.11), rgba(230, 213, 184, 0.05));
                border: 1px solid rgba(230, 213, 184, 0.16);
                box-shadow: 0 18px 50px rgba(0, 0, 0, 0.22);
            }

            .section-title {
                display: flex;
                align-items: center;
                gap: 14px;
                margin-bottom: 18px;
            }

            .section-icon {
                width: 18px;
                height: 18px;
                border-radius: 50%;
                background: linear-gradient(135deg, #F0A500, #E45826);
                box-shadow: 0 0 22px rgba(240, 165, 0, 0.55);
                flex-shrink: 0;
            }

            h2 {
                margin: 0;
                color: #F0A500;
                font-size: 30px;
            }

            .section p {
                font-size: 17px;
                line-height: 1.75;
                color: #f3e6cf;
            }

            .cards {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 18px;
                margin-top: 24px;
            }

            .card {
                padding: 24px;
                border-radius: 24px;
                background:
                    linear-gradient(180deg, rgba(230, 213, 184, 0.2), rgba(230, 213, 184, 0.07)),
                    rgba(27, 26, 23, 0.75);
                border: 1px solid rgba(240, 165, 0, 0.28);
                box-shadow: 0 14px 32px rgba(0, 0, 0, 0.28);
            }

            .card span {
                display: block;
                color: #e8c985;
                font-size: 14px;
                margin-bottom: 10px;
            }

            .card strong {
                display: block;
                color: #fff1da;
                font-size: 34px;
            }

            .alert-card strong {
                color: #ff6b4a;
            }

            .bar-area {
                margin-top: 24px;
            }

            .bar-label {
                display: flex;
                justify-content: space-between;
                margin-bottom: 8px;
                color: #f3e6cf;
                font-weight: bold;
            }

            .bar {
                width: 100%;
                height: 24px;
                background: rgba(27, 26, 23, 0.75);
                border-radius: 999px;
                overflow: hidden;
                margin-bottom: 22px;
                border: 1px solid rgba(240, 165, 0, 0.22);
            }

            .bar-fill-satellite {
                height: 100%;
                background: linear-gradient(135deg, #F0A500, #E45826);
            }

            .bar-fill-debris {
                height: 100%;
                background: linear-gradient(135deg, #E45826, #b83218);
            }

            .table-wrap {
                margin-top: 24px;
                overflow-x: auto;
                border-radius: 22px;
                border: 1px solid rgba(240, 165, 0, 0.24);
                background: rgba(27, 26, 23, 0.72);
            }

            table {
                width: 100%;
                border-collapse: collapse;
                min-width: 760px;
            }

            th,
            td {
                padding: 16px 18px;
                text-align: left;
                border-bottom: 1px solid rgba(230, 213, 184, 0.12);
                font-size: 15px;
            }

            th {
                color: #F0A500;
                background: rgba(27, 26, 23, 0.72);
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }

            td {
                color: #fff1da;
            }

            tr:last-child td {
                border-bottom: none;
            }

            .risk-normal {
                display: inline-block;
                padding: 6px 12px;
                border-radius: 999px;
                color: #1B1A17;
                background: #76d672;
                font-weight: bold;
            }

            .risk-alert {
                display: inline-block;
                padding: 6px 12px;
                border-radius: 999px;
                color: #fff3dc;
                background: #E45826;
                font-weight: bold;
            }

            .api-links {
                display: flex;
                flex-wrap: wrap;
                gap: 12px;
                margin-top: 22px;
            }

            .api-links a {
                display: inline-block;
                padding: 12px 18px;
                border-radius: 999px;
                text-decoration: none;
                font-weight: bold;
                color: #1B1A17;
                background: linear-gradient(135deg, #F0A500, #E45826);
                box-shadow: 0 12px 24px rgba(228, 88, 38, 0.24);
            }

            .about-devs {
                display: grid;
                grid-template-columns: 1fr;
                gap: 28px;
            }

            .dev-grid {
                display: grid;
                grid-template-columns: repeat(5, minmax(170px, 1fr));
                gap: 22px;
                margin-top: 18px;
            }

            .dev-card {
                min-height: 250px;
                padding: 22px 16px;
                border-radius: 26px;
                text-align: center;
                background:
                    linear-gradient(180deg, rgba(230, 213, 184, 0.2), rgba(230, 213, 184, 0.07)),
                    rgba(27, 26, 23, 0.75);
                border: 1px solid rgba(240, 165, 0, 0.28);
                box-shadow:
                    inset 0 1px 0 rgba(255, 255, 255, 0.18),
                    0 14px 32px rgba(0, 0, 0, 0.28);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }

            .dev-card:hover {
                transform: translateY(-6px);
                box-shadow:
                    inset 0 1px 0 rgba(255, 255, 255, 0.22),
                    0 24px 48px rgba(0, 0, 0, 0.34);
            }

            .dev-card img {
                width: 118px;
                height: 118px;
                border-radius: 50%;
                object-fit: cover;
                padding: 4px;
                background: linear-gradient(135deg, #F0A500, #E45826);
                border: 2px solid rgba(230, 213, 184, 0.7);
                box-shadow: 0 12px 24px rgba(0, 0, 0, 0.28);
            }

            .dev-card h3 {
                margin: 16px 0 8px;
                color: #fff1da;
                font-size: 18px;
            }

            .rm {
                display: inline-block;
                margin-top: 8px;
                padding: 6px 12px;
                border-radius: 999px;
                background: rgba(240, 165, 0, 0.16);
                color: #F0A500;
                font-weight: bold;
                font-size: 14px;
            }

            footer {
                text-align: center;
                padding: 28px;
                color: rgba(230, 213, 184, 0.72);
            }

            @media (max-width: 1050px) {
                .dev-grid {
                    grid-template-columns: repeat(3, 1fr);
                }

                .cards {
                    grid-template-columns: repeat(2, 1fr);
                }
            }

            @media (max-width: 720px) {
                .hero {
                    min-height: auto;
                    padding: 28px 16px;
                }

                .hero-glass {
                    padding: 30px 20px;
                }

                .section {
                    padding: 24px 18px;
                }

                .dev-grid {
                    grid-template-columns: 1fr;
                }

                .cards {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>

    <body>
        <header class="hero">
            <div class="hero-glass">
                <p class="tag">Space Code LTDA</p>
                <h1>OrbitalWatch Vision</h1>
                <p>
                    Dashboard de Visão Computacional para monitoramento de objetos orbitais,
                    detecção de satélites, lixo espacial e alertas de aproximação.
                </p>
            </div>
        </header>

        <main>
            <section class="section">
                <div class="section-title">
                    <div class="section-icon"></div>
                    <h2>Dashboard de Monitoramento</h2>
                </div>

                <p>
                    Os dados abaixo são gerados pelo sistema Python com OpenCV, salvos em JSON
                    e disponibilizados por esta API Flask em tempo real.
                </p>

                <div class="cards">
                    <div class="card">
                        <span>Total detectado</span>
                        <strong>{{ total }}</strong>
                    </div>

                    <div class="card">
                        <span>Satélites</span>
                        <strong>{{ satellites }}</strong>
                    </div>

                    <div class="card">
                        <span>Lixo espacial</span>
                        <strong>{{ debris }}</strong>
                    </div>

                    <div class="card alert-card">
                        <span>Alertas de risco</span>
                        <strong>{{ alerts }}</strong>
                    </div>
                </div>
            </section>

            <section class="section">
                <div class="section-title">
                    <div class="section-icon"></div>
                    <h2>Distribuição dos Objetos</h2>
                </div>

                <div class="bar-area">
                    <div class="bar-label">
                        <span>Satélites</span>
                        <span>{{ satellites_percent }}%</span>
                    </div>
                    <div class="bar">
                        <div class="bar-fill-satellite" style="width: {{ satellites_percent }}%;"></div>
                    </div>

                    <div class="bar-label">
                        <span>Lixo espacial</span>
                        <span>{{ debris_percent }}%</span>
                    </div>
                    <div class="bar">
                        <div class="bar-fill-debris" style="width: {{ debris_percent }}%;"></div>
                    </div>
                </div>
            </section>

            <section class="section">
                <div class="section-title">
                    <div class="section-icon"></div>
                    <h2>Últimas Análises</h2>
                </div>

                <p>
                    Abaixo estão as últimas análises adicionadas no arquivo
                    <strong>orbitalwatch_detections.json</strong>.
                </p>

                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Momento</th>
                                <th>Objetos</th>
                                <th>Satélites</th>
                                <th>Lixo espacial</th>
                                <th>Risco</th>
                            </tr>
                        </thead>

                        <tbody>
                            {% if history %}
                                {% for item in history %}
                                <tr>
                                    <td>{{ item.get("momento", "-") }}</td>
                                    <td>{{ item.get("objetos_no_frame", 0) }}</td>
                                    <td>{{ item.get("satelites", 0) }}</td>
                                    <td>{{ item.get("lixo_espacial", 0) }}</td>

                                    {% if item.get("risco_detectado", False) %}
                                        <td><span class="risk-alert">Detectado</span></td>
                                    {% else %}
                                        <td><span class="risk-normal">Normal</span></td>
                                    {% endif %}
                                </tr>
                                {% endfor %}
                            {% else %}
                                <tr>
                                    <td colspan="5">Nenhuma análise registrada ainda.</td>
                                </tr>
                            {% endif %}
                        </tbody>
                    </table>
                </div>

                <div class="api-links">
                    <a href="/api/status" target="_blank">Abrir API JSON</a>
                </div>
            </section>

            <section class="section">
                <div class="about-devs">
                    <div>
                        <div class="section-title">
                            <div class="section-icon"></div>
                            <h2>Quem Somos</h2>
                        </div>

                        <p>
                            A OrbitalWatch é uma solução criada para apoiar o monitoramento de objetos
                            orbitais, satélites e lixo espacial. O projeto une visão computacional,
                            análise de dados, dashboard e integração com API para simular uma central
                            inteligente de acompanhamento orbital.
                        </p>

                        <p>
                            Nosso objetivo é demonstrar como tecnologias de software, inteligência
                            artificial e automação podem contribuir para a proteção da infraestrutura
                            espacial e para o avanço da economia espacial.
                        </p>
                    </div>

                    <div>
                        <div class="section-title">
                            <div class="section-icon"></div>
                            <h2>Quem São os Devs</h2>
                        </div>

                        <div class="dev-grid">
                            <div class="dev-card">
                                <img src="/denise.png" alt="Foto de Denise Senise">
                                <h3>Denise Senise</h3>
                                <span class="rm">RM: 556006</span>
                            </div>

                            <div class="dev-card">
                                <img src="/larissa.png" alt="Foto de Larissa Rodrigues Lapa">
                                <h3>Larissa Rodrigues Lapa</h3>
                                <span class="rm">RM: 554517</span>
                            </div>

                            <div class="dev-card">
                                <img src="/mateus.png" alt="Foto de Mateus Leme">
                                <h3>Mateus Leme</h3>
                                <span class="rm">RM: 557803</span>
                            </div>

                            <div class="dev-card">
                                <img src="/david.png" alt="Foto de David Gabriel Gomes Fernandes">
                                <h3>David Gabriel Gomes Fernandes</h3>
                                <span class="rm">RM: 556020</span>
                            </div>

                            <div class="dev-card">
                                <img src="/vinicius.png" alt="Foto de Vinicius Augusto Neves Prestes">
                                <h3>Vinicius Augusto Neves Prestes</h3>
                                <span class="rm">RM: 559097</span>
                            </div>
                        </div>
                    </div>
                </div>
            </section>
        </main>

        <footer>
            <p>OrbitalWatch © 2026 — Visão computacional para o futuro espacial.</p>
        </footer>
    </body>
    </html>
    """

    return render_template_string(
        html,
        total=total,
        satellites=satellites,
        debris=debris,
        alerts=alerts,
        satellites_percent=satellites_percent,
        debris_percent=debris_percent,
        history=history
    )


if __name__ == "__main__":
    print("OrbitalWatch Vision Dashboard rodando em http://127.0.0.1:5000")
    app.run(debug=False)