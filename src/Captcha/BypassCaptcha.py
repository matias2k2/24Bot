#codigo do captcha
import asyncio
from seleniumbase import SB

async def tem_captcha(page, espera=5000):
    seletores = (
        "iframe[src*='recaptcha'], iframe[src*='hcaptcha'], "
        "iframe[src*='turnstile'], iframe[src*='challenges.cloudflare.com'], "
        ".g-recaptcha, .h-captcha, .cf-turnstile, "
        "#challenge-form, #challenge-running, input[name='cf-turnstile-response']"
    )
    try:
        await page.locator(seletores).first.wait_for(state="attached", timeout=espera)
        return True
    except Exception:
        pass

    titulo = (await page.title()).lower()
    texto = (await page.content()).lower()
    pistas = ["just a moment", "um momento", "verifying you are human",
              "verificando se você é humano", "captcha"]
    return any(p in titulo or p in texto for p in pistas)

""""
def handleCaptcha(sb):
    sb.sleep(13)
    if not sb.is_element_present("#login-submit"):
        print("Obersevacao do codigo ")
        sb.activate_cdp_mode(sb.get_current_url())
        sb.solve_captcha()
        sb.sleep(12)
        sb.wait_for_element("#login-submit", timeout=3)
        sb.sleep(12)
    sb.sleep(11)
"""
def handleCaptcha(sb):
    sb.sleep(13)
    sb.cdp.solve_captcha()
    sb.sleep(12)