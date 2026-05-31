# Amazon Books Scraper

Scraper desenvolvido em Python para coletar dados de livros de programação da Amazon Brasil.

## Funcionalidades

- Coleta título, preço, avaliação, número de avaliações e link de cada livro
- Paginação automática
- Detecção automática de CAPTCHA e bloqueios com screenshot
- Simulação de comportamento humano com delays aleatórios e scroll
- Headers e propriedades de browser reais para evitar detecção
- Saída em CSV e JSON
- Containerizado com Docker

## Tecnologias

- Python 3.12
- Playwright (Chromium)
- BeautifulSoup4
- pandas
- Docker + Docker Compose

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