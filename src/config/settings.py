#settings funcoes auxilhares 
import asyncio
import os
from playwright.async_api import async_playwright
from seleniumbase import SB
from dotenv import load_dotenv

from main import PASSWORD, USERNAME



async def campos_essecial(ctx,page):
    """Devolve só o essencial: URL, título e nomes dos cookies."""
    email = page.locator("#email")
    senha = page.locator("#password")
    token = page.locator("input[name='cf-turnstile-response']")
    botao = page.get_by_role("button", name="Sign In")

    return {
        "email": await email.input_value(),
        "senha_preenchida": bool(await senha.input_value()),
        "captcha_resolvido": bool(await token.input_value()),
        "botao_ativo": await botao.is_enabled(),
    }

async def fazer_login(page):
    """Preenche email e password e clica em Sign In."""
    await page.locator("#email").fill(USERNAME)
    await page.locator("#password").fill(PASSWORD)
    await page.get_by_role("button", name="Sign In").click()