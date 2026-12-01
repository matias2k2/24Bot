import logging

from playwright.async_api import Page, expect

log = logging.getLogger("otp")


class OtpPage:
    def __init__(self, page: Page):
        self.page = page
        self.campo = page.locator("input[formcontrolname='otp']").first
        # botão dentro do formulário que contém o campo do OTP
        self.botao = page.locator(
            "form:has(input[formcontrolname='otp']) button"
        ).first

    async def visivel(self, timeout=15000) -> bool:
        """True se a página do OTP apareceu."""
        try:
            await self.campo.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    async def preencher(self, codigo: str) -> bool:
        await self.campo.wait_for(state="visible", timeout=30000)
        await self.campo.click()
        await self.campo.fill("")
        await self.campo.press_sequentially(codigo, delay=100)

        # confirma que o valor ficou mesmo no campo
        if await self.campo.input_value() != codigo:
            log.warning("Valor do campo diferente do OTP, a tentar fill().")
            await self.campo.fill(codigo)

        # o botão só ativa com OTP preenchido e Turnstile resolvido
        try:
            await expect(self.botao).to_be_enabled(timeout=45000)
        except Exception:
            log.warning("Botão Sign In continua desativado (Turnstile por resolver?).")
            return False

        await self.botao.click()
        log.info("OTP submetido.")
        return True