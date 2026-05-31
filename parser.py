import logging
import re
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

def parse_livros(html: str) -> list[dict]:
    """
    Extrai dados dos livros da página de resultados da Amazon.
    Usa .get() e try/except em tudo — HTML da Amazon é inconsistente,
    campos podem estar ausentes em qualquer produto.
    """
    soup = BeautifulSoup(html, "html.parser")
    livros = []

    resultados = soup.select("div[data-component-type='s-search-result']")
    logger.info(f"Encontrados {len(resultados)} resultados na página")

    for item in resultados:
        try:
            livro = extrair_dados_livro(item)
            if livro:
                livros.append(livro)
        except Exception as e:
            logger.warning(f"Erro ao extrair livro: {e}")
            continue
    return livros

def extrair_dados_livro(item) -> dict | None:
    """
    Extrai os dados de um único card de livro.
    Retorna None se não conseguir extrair o mínimo (título + link).
    """

    titulo_el = item.select_one("h2.a-text-normal span")
    if not titulo_el:
        titulo_el = item.select_one("h2 span")
    if not titulo_el:
        return None
    titulo = titulo_el.text.strip()

    link_el = item.select_one("h2 a")
    if not link_el:
        link_el = item.select_one("a.a-link-normal")
    link = "https://www.amazon.com.br" + str(link_el["href"]) if link_el else None

    preco = extrair_preco(item)

    avaliacao_el = item.select_one("span[aria-label*='estrelas']")
    if not avaliacao_el:
        avaliacao_el = item.select_one("span[aria-label*='stars']")
    avaliacao = avaliacao_el["aria-label"].strip() if avaliacao_el else "Sem avaliação"

    num_avaliacoes_el = item.select_one("span[aria-label*='classificações']")
    if not num_avaliacoes_el:
        num_avaliacoes_el = item.select_one("a span.a-size-base")
    num_avaliacoes = num_avaliacoes_el.text.strip() if num_avaliacoes_el else "0"

    asin = item.get("data-asin", None)

    return {
        "asin": asin,
        "titulo": titulo,
        "preco": preco,
        "avaliacao": avaliacao,
        "num_avaliacoes": num_avaliacoes,
        "link": link
    }

def extrair_preco(item) -> str:
    """
    A Amazon separa o preço em duas partes no HTML:
    parte inteira (.a-price-whole) e centavos (.a-price-fraction).
    Essa função junta as duas partes.
    """
    try:
        inteiro = item.select_one(".a-price-whole")
        centavos = item.select_one(".a-price-fraction")
        
        if inteiro and centavos:
            return f"R$ {inteiro.text.strip()}{centavos.text.strip()}"
        elif inteiro:
            return f"R$ {inteiro.text.strip()}"
        else:
            return "Preço Indisponível"
    except Exception:
        return "Preço Indisponível"

def get_proxima_pagina(html: str) -> str | None:
    """
    Verifica se existe botão de próxima página.
    Retorna a URL completa ou None se for a última página.
    """
    soup = BeautifulSoup(html, "html.parser")

    next_btn = soup.select_one("a.s-pagination-next")
    if not next_btn:
        return None
    
    classes = next_btn.get("class") or []
    if "s-pagination-disabled" in list(classes):
        return None
    
    href = next_btn.get("href")
    if href:
        return "https://www.amazon.com.br" + str(href)
    
    return None
