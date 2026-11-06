import asyncio
import os
from playwright.async_api import async_playwright
from seleniumbase import SB
from dotenv import load_dotenv
from Login.loginPage import LoginPage
from Captcha.BypassCaptcha import tem_captcha, handleCaptcha

load_dotenv()
LOGIN_URL = os.getenv("LOGIN_URL")
USERNAME = os.getenv("VFS_USERNAME")
PASSWORD = os.getenv("PASSWORD")


async def main(sb):
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://localhost:9222")
        page = browser.contexts[0].pages[0]
        login = LoginPage(page)
        try:
            if await tem_captcha(page):
                print("Captcha detectado.")
                await asyncio.to_thread(handleCaptcha, sb)

            print("Abas:", [pg.url for pg in browser.contexts[0].pages])
            print("Título:", await page.title())
            await page.screenshot(path="depois_captcha.png", full_page=True)
            
            await login.fazer_login(USERNAME, PASSWORD)
        except Exception as erro:
            print("Ocorreu um erro inesperado:", erro)


if __name__ == "__main__":
    with SB(uc=True, test=True, chromium_arg="--remote-debugging-port=9222") as sb:
        sb.activate_cdp_mode(LOGIN_URL)   # abre a página uma única vez
        sb.sleep(3)
        asyncio.run(main(sb))