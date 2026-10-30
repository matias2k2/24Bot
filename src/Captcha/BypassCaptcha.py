from playwright.sync_api import sync_playwright
from seleniumbase import SB


async def tem_captcha(page):
    seletores = (
        "iframe[src*='recaptcha'], iframe[src*='hcaptcha'], "
        "iframe[src*='turnstile'], iframe[src*='challenges.cloudflare.com'], "
        ".g-recaptcha, .h-captcha, .cf-turnstile"
    )
    return await page.locator(seletores).count() > 0


async def handleCaptcha():
    with SB(uc=True, test=True) as sb:
        sb.sleep(3)
        if not sb.is_element_present("#login-submit"):
            sb.solve_captcha()
            sb.sleep(12)
            sb.wait_for_element("#login-submit", timeout=3)
            sb.sleep(12)
        sb.sleep(11)
   