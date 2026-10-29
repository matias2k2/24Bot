from playwright.sync_api import sync_playwright
from seleniumbase import SB

async def tem_captcha(page) -> bool:
    seletor = 'iframe[src*="captcha"], iframe[src*="turnstile"]'
    return await page.locator(seletor).count() > 0

async def handleCaptcha():
    with SB(uc=True, test=True) as sb:
        sb.sleep(13)
        if not sb.is_element_present("#login-submit"):
            sb.solve_captcha()
            sb.sleep(12)
            sb.wait_for_element("#login-submit", timeout=3)
            sb.sleep(12)
        sb.sleep(11)
   