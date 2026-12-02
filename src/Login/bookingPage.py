import logging

from playwright.async_api import Page

log = logging.getLogger("booking")


class BookingPage:
    def __init__(self, page: Page):
        self.page = page
        # qualquer botão com o texto "Start New Booking"
        self.botao = page.locator("button", has_text="Start New Booking")

    async def clicar_se_existir(self, timeout=15000) -> bool:
        """Clica em 'Start New Booking' se aparecer. Devolve True se clicou."""
        try:
            total = await self.botao.count()
            for i in range(total):
                b = self.botao.nth(i)
                if await b.is_visible():
                    await b.click(timeout=timeout)
                    log.info("Cliquei em 'Start New Booking'.")
                    return True

            # ainda não apareceu: espera um pouco pelo botão visível
            visivel = self.botao.locator("visible=true").first
            await visivel.wait_for(state="visible", timeout=timeout)
            await visivel.click()
            log.info("Cliquei em 'Start New Booking'.")
            return True
        except Exception:
            log.info("Botão 'Start New Booking' não apareceu.")
            return False