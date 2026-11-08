from playwright.async_api import Page, Locator


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email: Locator = page.locator("#email")
        self.password: Locator = page.locator("#password")
        self.submit: Locator = page.get_by_role("button", name="Sign In")
        self.cookies: Locator = page.locator("#onetrust-accept-btn-handler")

    async def aceitar_cookies(self, timeout=5000) -> bool:
        """Procura o botão 'Accept All Cookies' e clica se existir."""
        try:
            await self.cookies.wait_for(state="visible", timeout=timeout)
            await self.cookies.click()
            await self.cookies.wait_for(state="hidden", timeout=5000)
            return True
        except Exception:
            return False  # botão não apareceu

    async def fazer_login(self, email: str, password: str):
        await self.aceitar_cookies()
        await self.email.wait_for(state="visible", timeout=60000)
        await self.email.fill(email)
        await self.password.fill(password)
        await self.submit.click()

    async def open(self, url: str):
        await self.page.goto(url)