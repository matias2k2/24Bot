from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # Abrir o navegador (headless=False mostra a janela)
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    # Ir para uma página
    page.goto("https://google.com")

    # Ler o título e o texto de um elemento
    print("Título:", page.title())
    print("Cabeçalho:", page.inner_text("h1"))

    # Tirar uma captura de ecrã
    page.screenshot(path="captura.png")

    # Fechar o navegador
    browser.close()