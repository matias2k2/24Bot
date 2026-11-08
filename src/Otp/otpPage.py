from playwright.async_api import Page


class OtpPage:
    def __init__(self, page: Page):
        self.page = page
        # AJUSTA estes seletores ao site
        self.campo = page.locator("input[name='otp'], input[type='tel'], #otp").first
        self.botao = page.get_by_role("button", name="Verify")

    async def preencher(self, codigo: str):
        await self.campo.wait_for(state="visible", timeout=30000)
        await self.campo.fill(codigo)
        await self.botao.click()