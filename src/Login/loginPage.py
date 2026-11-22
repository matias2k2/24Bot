import logging
from playwright.async_api import Page, Locator

log = logging.getLogger("login")


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email: Locator = page.locator("#email")
        self.password: Locator = page.locator("#password")
        self.submit: Locator = page.get_by_role("button", name="Sign In")
        self.cookies: Locator = page.locator("#onetrust-accept-btn-handler")

    async def ativar_cookies_automatico(self):
        """Regista o handler: clica sempre que o banner aparecer."""
        async def _clicar(locator):
            await locator.click()
            log.info("Cookies aceites.")

        await self.page.add_locator_handler(self.cookies, _clicar)

    async def fazer_login(self, email: str, password: str):
        await self.email.wait_for(state="visible", timeout=60000)
        await self.email.fill(email)
        await self.password.fill(password)
        await self.submit.click()

    async def open(self, url: str):
        await self.page.goto(url)