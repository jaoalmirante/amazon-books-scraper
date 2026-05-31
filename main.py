import logging
import time
from dotenv import load_dotenv
from scraper import criar_browser, buscar_pagina, fechar_browser, BASE_URL
from parser import parse_livros, get_proxima_pagina
from storage import salvar_tudo
from auth import fazer_login, salvar_cookies, carregar_cookies

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

MAX_PAGINAS = 7

def coletar_livros() -> list[dict]:
    """
    Navega pelas páginas de resultado da Amazon
    coletando dados de livros de programação.
    """
    playwright, browser, context, page = criar_browser()
    todos_livros = []
    url_atual = BASE_URL
    pagina = 1

    try:
        if not carregar_cookies(page):
            sucesso = fazer_login(page)
            if not sucesso:
                logger.error("Login falhou — verifique os screenshots em output/")
                return []
            salvar_cookies(page)

        while url_atual and pagina <= MAX_PAGINAS:
            logger.info(f"Coletando página {pagina} — {url_atual}")

            html = buscar_pagina(page, url_atual)

            if html is None:
                logger.warning(f"Falha na página {pagina} — encerrando coleta")
                break
            
            livros = parse_livros(html)

            if not livros:
                logger.warning(f"Nenhum livro extraído da página {pagina} — possível mudança no HTML")
                break

            todos_livros.extend(livros)
            logger.info(
                f"Página {pagina} — {len(livros)} livros coletados "
                f"(total: {len(todos_livros)})"
            )

            proxima = get_proxima_pagina(html)
            url_atual = proxima if proxima else None
            pagina += 1
    except KeyboardInterrupt:
        logger.warning("Interrompido pelo usuário — salvando dados coletados até agora")

    except Exception as e:
        logger.error(f"Erro inesperado: {e}")

    finally:
        fechar_browser(playwright, browser, context)

    return todos_livros

def main():
    logger.info("Iniciando scraper — Amazon livros de programação")
    inicio = time.time()

    dados = coletar_livros()

    if dados:
        salvar_tudo(dados)
        duracao = time.time() - inicio
        logger.info(f"Concluído — {len(dados)} livros salvos em {duracao:.1f}s")
    else:
        logger.warning("Nenhum dado coletado — verifique os logs e os screenshots em output/")

if __name__ == "__main__":
    main()