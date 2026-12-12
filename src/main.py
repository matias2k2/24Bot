import asyncio
import logging
import os

from dotenv import load_dotenv
from playwright.async_api import async_playwright
from seleniumbase import SB

from Agent.agente import Agente, Resultado
from Login.loginPage import LoginPage
from Login.bookingPage import *
from Captcha.BypassCaptcha import tem_captcha, handleCaptcha
from Otp.otpEmail import OtpEmail
from Otp.otpPage import OtpPage
from Agent.agenteOtp import AgenteOtp, ResultadoOtp

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("main")

LOGIN_URL = os.getenv("LOGIN_URL")
USERNAME = os.getenv("VFS_USERNAME")
PASSWORD = os.getenv("PASSWORD")
CDP_URL = os.getenv("CDP_URL", "http://localhost:9222")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
REMETENTE = "vfshelpline.com"
MAX_TENTATIVAS = 5


async def obter_page(browser):
    """Escolhe o separador do VFS (não assume que é o primeiro)."""
    for ctx in browser.contexts:
        for pg in ctx.pages:
            if "vfsglobal" in pg.url:
                return pg
    return browser.contexts[0].pages[0]


async def main(sb):
    if not all([LOGIN_URL, USERNAME, PASSWORD, EMAIL_USER, EMAIL_APP_PASSWORD]):
        log.error("Faltam variáveis no .env.")
        return

    agente = Agente()
    otp_email = OtpEmail(EMAIL_USER, EMAIL_APP_PASSWORD, remetente=REMETENTE)

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        page = await obter_page(browser)
        login = LoginPage(page)
        otp_page = OtpPage(page)
        booking = BookingPage(page)

        async def resolver_captcha()-> bool:
            try:
                if await tem_captcha(page):
                    await asyncio.to_thread(handleCaptcha, sb)
                    return True
            except Exception:
                log.exception("Erro no tem_captcha/handleCaptcha")
            return False

        agente_otp = AgenteOtp(otp_email, otp_page, page,
                               captcha_cb=resolver_captcha)

        await login.ativar_cookies_automatico()

        try:
            await asyncio.to_thread(otp_email.conectar)

            for n in range(1, MAX_TENTATIVAS + 1):
                # 1. captcha
                if await tem_captcha(page):
                    await asyncio.to_thread(handleCaptcha, sb)

                # 2. marco do último e-mail ANTES do login + login
                uid = await agente_otp.preparar()
                await login.fazer_login(USERNAME, PASSWORD)

                # 3. OTP: o agente trata de tudo
                res_otp = await agente_otp.resolver(uid)
                log.info("OTP: %s", res_otp.value)
                if res_otp in (ResultadoOtp.SEM_EMAIL, ResultadoOtp.REJEITADO,
                               ResultadoOtp.CAPTCHA):
                    await asyncio.sleep(5 * n)
                    continue

                # 4. avaliar
                limite = agente.escolher_limite()
                res, dur = await agente.avaliar(page, limite)
                agente.aprender(limite, res, dur)
                log.info("tentativa=%d limite=%ss %.1fs %s", n, limite, dur, res.value)
                
                

                #5 verfica se dar para continuar 
                categoria = await booking.escolher_categoria_automatico()
                if categoria:
                    await booking.clicar_se_continuar()

                    
                if agente.deve_parar(res):
                    log.info("PARADO pelo agente. Resultado final: %s", res.value)
                    return

                await asyncio.sleep(agente.pausa(n, res))

            log.warning("PARADO: acabaram as %d tentativas.", MAX_TENTATIVAS)
            await page.screenshot(path="falhou.png")
        except Exception:
            log.exception("PARADO por erro inesperado")
            await page.screenshot(path="erro.png")
        finally:
            otp_email.fechar()


if __name__ == "__main__":
    with SB(uc=True, test=True, chromium_arg="--remote-debugging-port=9222") as sb:
        sb.activate_cdp_mode(LOGIN_URL)
        sb.sleep(3)
        asyncio.run(main(sb))
        # mantém o Chrome aberto para veres o resultado
        input("\nTerminado. Carrega ENTER para fechar o Chrome...")