import asyncio
import logging
import os

from dotenv import load_dotenv
from playwright.async_api import async_playwright
from seleniumbase import SB

from Agent.agente import Agente, Resultado
from Login.loginPage import LoginPage
from Captcha.BypassCaptcha import tem_captcha, handleCaptcha
from Otp.otpEmail import OtpEmail
from Otp.otpPage import OtpPage

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("main")

LOGIN_URL = os.getenv("LOGIN_URL")
USERNAME = os.getenv("VFS_USERNAME")
PASSWORD = os.getenv("PASSWORD")
CDP_URL = os.getenv("CDP_URL", "http://localhost:9222")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
MAX_TENTATIVAS = 5


async def main(sb):
    if not all([LOGIN_URL, USERNAME, PASSWORD, EMAIL_USER, EMAIL_APP_PASSWORD]):
        log.error("Faltam variáveis no .env.")
        return

    agente = Agente()
    otp_email = OtpEmail(EMAIL_USER, EMAIL_APP_PASSWORD, remetente="vfsglobal")

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        page = browser.contexts[0].pages[0]
        login = LoginPage(page)
        otp_page = OtpPage(page)

        try:
            # feitos uma só vez
            await asyncio.to_thread(otp_email.conectar)
            if await login.aceitar_cookies():
                log.info("Cookies aceites.")

            for n in range(1, MAX_TENTATIVAS + 1):
                if await tem_captcha(page):
                    await asyncio.to_thread(handleCaptcha, sb)

                # guarda o último e-mail ANTES do login
                uid = await asyncio.to_thread(otp_email.ultimo_uid)

                await login.fazer_login(USERNAME, PASSWORD)

                # espera o OTP e preenche
                codigo = await asyncio.to_thread(otp_email.esperar_otp, uid)
                if codigo:
                    log.info("OTP recebido.")
                    await otp_page.preencher(codigo)
                else:
                    log.warning("OTP não chegou a tempo.")

                # avalia o resultado final
                limite = agente.escolher_limite()
                res, dur = await agente.avaliar(page, limite)
                agente.aprender(limite, res, dur)
                log.info("tentativa=%d limite=%ss %.1fs %s", n, limite, dur, res.value)

                if res is Resultado.OK:
                    await page.screenshot(path="login_ok.png")
                if agente.deve_parar(res):
                    return

                await asyncio.sleep(agente.pausa(n, res))

            await page.screenshot(path="falhou.png")
        except Exception:
            log.exception("Erro inesperado")
            await page.screenshot(path="erro.png")
        finally:
            otp_email.fechar()


if __name__ == "__main__":
    with SB(uc=True, test=True, chromium_arg="--remote-debugging-port=9222") as sb:
        sb.activate_cdp_mode(LOGIN_URL)
        sb.sleep(3)
        asyncio.run(main(sb))