# OrbitalWatch IOT

## Explicação

O **OrbitalWatch IOT** é uma solução de Visão Computacional desenvolvida em Python para monitoramento de objetos orbitais em um cenário simulado.

O sistema utiliza a webcam para capturar imagens em tempo real, processa os frames com OpenCV e identifica satélites e lixo espacial. A aplicação classifica os objetos detectados, contabiliza, identifica possíveis aproximações de risco e salva os dados em um arquivo JSON.

Além da detecção em tempo real, o projeto possui uma API local com Flask e um dashboard web para visualização dos resultados, incluindo total de objetos detectados, quantidade de satélites, quantidade de lixo espacial, alertas de risco e histórico das últimas análises.

## Tecnologias utilizadas

* Python
* OpenCV
* NumPy
* Flask
* JSON
* Webcam

## Modelo de IA utilizado

A solução utiliza um modelo de Machine Learning supervisionado do tipo KNN, implementado com o módulo `cv2.ml.KNearest_create()` do OpenCV.

O modelo é treinado com amostras representando dois tipos de objetos orbitais:

- Satélite
- Lixo espacial

Para cada objeto detectado pela câmera, o sistema extrai características visuais e de movimento:

- área do objeto;
- proporção entre largura e altura;
- circularidade;
- velocidade aproximada.

Essas características são enviadas ao modelo KNN, que realiza a classificação automática do objeto detectado.

A detecção visual é feita com OpenCV, enquanto a classificação é feita pelo modelo de IA.

## Como instalar

Clone ou baixe o projeto e acesse a pasta:

```bash
cd OrbitalWatchIOT
```

Instale as dependências:

```bash
py -m pip install -r requirements.txt
```

## Como usar

Primeiro, execute o sistema de visão computacional:

```bash
py OrbitalWatchVision.py
```

Depois, em outro terminal, execute o dashboard:

```bash
py api_dashboard.py
```

Abra no navegador:

```text
http://127.0.0.1:5000
```

Para visualizar a API em JSON:

```text
http://127.0.0.1:5000/api/status
```

## Como testar

Para testar a detecção, utilize um cenário com fundo escuro e objetos claros ou brilhantes.

Exemplos:

* fundo preto com pontos brancos;
* vídeo ou animação espacial no monitor;
* objetos claros se movimentando na frente da webcam;
* simulação de satélites e detritos em uma tela.

Quando o sistema detectar objetos próximos demais, será exibido um alerta de risco de aproximação.
## Video demonstração

[![Veja a demonstração no YouTube](https://youtube.com)](https://youtu.be/HXd7VygwC1c)

## Estrutura do projeto

```text
OrbitalWatchIOT/
│
├── OrbitalWatchVision.py
├── api_dashboard.py
├── orbitalwatch_detections.json
└── requirements.txt
```

## Desenvolvedores

| Nome                           | RM        |
| ------------------------------ | --------- |
| Denise Senise                  | RM 556006 |
| David Gabriel Gomes Fernandes  | RM 556020 |
| Larissa Rodrigues Lapa         | RM 554517 |
| Mateus Leme                    | RM 557803 |
| Vinicius Augusto Neves Prestes | RM 559097 |
