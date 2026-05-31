import json
import logging
import os
import re
from pathlib import Path
from playwright.sync_api import Page
from scraper import espera_humana

logger = logging.getLogger(__name__)

def fazer_login(page: Page) -> bool:
    """
    Realiza login na Amazon com as credenciais do .env.
    Retorna True se login bem sucedido, False caso contrário.
    """
    email = os.getenv("AMAZON_EMAIL")
    senha = os.getenv("AMAZON_PASSWORD")

    if not email or not senha:
        logger.error("AMAZON_EMAIL ou AMAZON_PASSWORD não definidos no .env")
        return False
    
    try:
        logger.info("Iniciando login na Amazon")
        page.goto("https://www.amazon.com.br/gp/sign-in.html", wait_until="domcontentloaded", timeout=40000)
        espera_humana(2.0, 3.0)

        tem_email = page.locator("input[type='email']:visible, #ap_email:visible").count() > 0
        tem_senha = page.locator("#ap_password:visible").count() > 0
        ja_logado = "Olá," in page.content() or "gp/cart" in page.url

        if ja_logado:
            logger.info("Usuário já está logado")
            return True
        
        elif tem_email:
            logger.info("Tela de email detectada")
            for seletor in ["input[type='email']", "input[name='email']", "#ap_email"]:
                if page.locator(f"{seletor}:visible").count() > 0:
                    page.fill(seletor, email)
                    break
            for seletor in ["#continue", "input[type='submit']", "button[type='submit']"]:
                if page.locator(seletor).count() > 0:
                    page.click(seletor)
                    break
            page.wait_for_selector("#ap_password:visible", timeout=15000)
        elif tem_senha:
            logger.info("Tela de senha detectada — Amazon lembrou o usuário")
        else:
            logger.error("Tela de login não reconhecida — salvando screenshot")
            page.screenshot(path="output/login_tela_desconhecida.png")
            return False

        page.fill("#ap_password", senha)
        for seletor in ["#signInSubmit", "input[type='submit']", "button[type='submit']"]:
            if page.locator(seletor).count() > 0:
                page.click(seletor)
                break

        page.wait_for_load_state("domcontentloaded", timeout=20000)

        html = page.content()
        if "ap/cvf" in page.url or "auth-workflow" in page.url:
            logger.warning("Amazon pediu verificação adicional (OTP/2FA) — salvando screenshot")
            page.screenshot(path="output/login_verificacao.png")
            return False
        
        if "captcha" in html.lower():
            logger.warning("CAPTCHA detectado no login — salvando screenshot")
            page.screenshot(path="output/login_captcha.png")
            return False
        
        page.goto("https://www.amazon.com.br", wait_until="domcontentloaded", timeout=30000)

        logger.info("Login realizado com sucesso")
        page.screenshot(path="output/login_sucesso.png")
        return True
    
    except Exception as e:
        logger.error(f"Erro durante login: {e}")
        page.screenshot(path="output/login_erro.png")
        return False

def salvar_cookies(page: Page, caminho: str = "output/cookies.json") -> None:
    """
    Salva os cookies da sessão após login.
    Permite reutilizar a sessão sem precisar logar novamente.
    """
    
    cookies = page.context.cookies()
    with open(caminho, "w") as f:
        json.dump(cookies, f, indent=2)
    logger.info(f"Cookies salvos em {caminho}")

def carregar_cookies(page: Page, caminho: str = "output/cookies.json") -> bool:
    """
    Carrega cookies de uma sessão anterior.
    Evita fazer login toda vez que o scraper rodar.
    """

    if not Path(caminho).exists():
        logger.info(f"Nenhum cookie salvo encontrado — login necessário")
        return False
    
    try:
        with open(caminho) as f:
            cookies = json.load(f)
        page.context.add_cookies(cookies)

        page.goto("https://www.amazon.com.br", wait_until="domcontentloaded", timeout=30000)
        html = page.content()

        if "Olá, faça seu login" in html or "Faça seu login" in html or "Fazer login" in html:
            logger.info("Cookies expirados — login necessário")
            return False
        logger.info("Sessão válida — login não necessário")
        return True
    
    except Exception as e:
        logger.error(f"Erro ao carregar cookies: {e}")
        return False