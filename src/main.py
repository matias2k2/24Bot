#main.py
import asyncio
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv
from Login.loginPage import LoginPage
from Captcha.BypassCaptcha import tem_captcha
from Captcha.BypassCaptcha import handleCaptcha

load_dotenv()
LOGIN_URL = os.getenv("LOGIN_URL")
USERNAME = os.getenv("VFS_USERNAME")
PASSWORD = os.getenv("PASSWORD")

print("URL:",LOGIN_URL)
#print("Página atual:", page.url)
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        try:
            page = await browser.new_page()
            login = LoginPage(page)
            await login.open(LOGIN_URL)
            
            if await tem_captcha(page):   
                print("Matias Goncalves Adelina")       # 2. verificar captcha
                await handleCaptcha()
            
            await login.fazer_login(USERNAME, PASSWORD)

            await page.wait_for_timeout(3000)
        except Exception as erro:
            print("Ocorreu um erro inesperado:", erro)
        finally:
            await browser.close()


asyncio.run(main())