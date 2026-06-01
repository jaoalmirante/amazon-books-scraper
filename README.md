# Amazon Books Scraper

Scraper desenvolvido em Python para coletar dados de livros de programação da Amazon Brasil, com autenticação, persistência de sessão e detecção de bloqueios.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-containerized-2496ED?logo=docker&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-45ba4b?logo=playwright&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/status-concluído-success)

## Funcionalidades

- Coleta título, preço, avaliação, número de avaliações e link de cada livro
- Paginação automática (configurável via `MAX_PAGINAS`)
- Autenticação completa com login e persistência de cookies entre execuções
- Detecção automática de CAPTCHA, bloqueios e telas de login desconhecidas com screenshot
- Simulação de comportamento humano com delays aleatórios e scroll gradual
- Headers, User-Agent e propriedades de browser reais para evitar detecção
- Retry automático com backoff exponencial em caso de falha
- Saída em CSV e JSON
- Containerizado com Docker

## Tecnologias

- Python 3.12
- Playwright (Chromium)
- BeautifulSoup4
- pandas
- python-dotenv
- Docker + Docker Compose

## Configuração

Crie um arquivo `.env` na raiz do projeto com suas credenciais da Amazon:

```
AMAZON_EMAIL=seu@email.com
AMAZON_PASSWORD=suasenha
```

> ⚠️ O arquivo `.env` já está no `.gitignore` e nunca será versionado.

## Como rodar

### Com Docker (recomendado)
```bash
docker-compose up --build
```

### Localmente
```bash
pip install -r requirements.txt
playwright install chromium
python main.py
```

Os arquivos gerados ficam na pasta `output/`.

## Estrutura do projeto

```
amazon-books-scraper/
├── main.py          # orquestrador do fluxo
├── scraper.py       # requisições HTTP e browser
├── parser.py        # extração de dados do HTML
├── storage.py       # salvamento em CSV e JSON
├── auth.py          # autenticação e gerenciamento de cookies
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── output/          # arquivos gerados (CSV, JSON, screenshots)
```
