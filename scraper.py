import logging
import random
import time
from playwright.sync_api import sync_playwright, Page, Browser

logger = logging.getLogger(__name__)

BASE_URL = "https://www.amazon.com.br/s?k=livros+de+programacao&i=stripbooks"

def criar_browser() -> tuple:
    """
    Inicia o Playwright e abre um browser Chromium.
    Retorna o objeto playwright, browser e page para
    podermos fechar tudo corretamente no final.
    """
    playwright = sync_playwright().start()

    browser = playwright.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--single-process"
        ]
    )

    context = browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        locale="pt-BR",
        timezone_id="America/Recife",
        viewport={"width": 1366, "height": 768}
    )

    page = context.new_page()

    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    """)

    return playwright, browser, context, page

def espera_humana(min_s: float = 1.0, max_s: float = 3.0):
    """
    Aguarda um tempo aleatório simulando comportamento humano.
    """
    espera = random.uniform(min_s, max_s)
    time.sleep(espera)

def buscar_pagina(page: Page, url: str) -> str | None:
    """
    Navega até a URL e retorna o HTML da página.
    Detecta CAPTCHA e bloqueios automaticamente.
    """

    try:
        espera_humana()

        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        try:
            page.wait_for_selector("h2.a-text-normal span", timeout=20000)
        except Exception:
            logger.warning("wait_for_selector expirou — tentando continuar mesmo assim")
            espera_humana(3.0, 5.0)

        page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
        espera_humana(1.5, 2.5)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        espera_humana(2.0, 3.0)
        html = page.content()

        if "captcha" in html.lower():
            logger.warning("CAPTCHA detectado — salvando screenshot para análise")
            page.screenshot(path="output/captcha_detectado.png")
            return None
        
        if "Sorry, we just need to make sure" in html or "api-services-support@amazon.com" in html:
            logger.warning("Bloqueio da Amazon detectado")
            page.screenshot(path="output/bloqueio_detectado.png")
            return None
        return html
    except Exception as e:
        logger.error(f"Erro ao navegar para {url}: {e}")
        return None


def fechar_browser(playwright, browser, context):
    """
    Fecha o browser e encerra o Playwright corretamente.
    """
    context.close()
    browser.close()
    playwright.stop()