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

    # Verifica se as vagas já estão disponíveis: o botão "Continue" só fica activo nesse caso
    async def clicar_se_continuar(self, timeout=15000) -> bool:
        """Clica em 'Continue/Continuar' se estiver activo (vagas disponíveis)."""
        try:
            botao = self.page.locator("button").filter(
                has_text=re.compile(r"continue|continuar", re.I)
            ).locator("visible=true").first
            await botao.wait_for(state="visible", timeout=timeout)

            if not await botao.is_enabled():
                log.info("'Continuar' está desactivado: sem vagas.")
                return False

            await botao.click()
            log.info("Cliquei em 'Continuar': vagas disponíveis.")
            return True
        except Exception:
            log.info("Botão 'Continuar' não apareceu.")
            return False

    # Escolhe automaticamente a primeira categoria disponível, por ordem de preferência
    async def escolher_categoria_automatico(
        self,
        preferencia=("Visto Nacional", "Visto Schengen"),
        timeout=10000,
    ) -> str | None:
        """
        Abre cada mat-select, procura as categorias da lista de preferência
        e clica na primeira que não esteja desactivada.
        Devolve o texto escolhido, ou None se nenhuma estiver disponível.
        """
        try:
            selects = self.page.locator("mat-select")
            total = await selects.count()

            for i in range(total):
                sel = selects.nth(i)
                if not await sel.is_visible():
                    continue

                await sel.click()
                opcoes = self.page.locator("div[role='listbox'] mat-option")
                try:
                    await opcoes.first.wait_for(state="visible", timeout=timeout)
                except Exception:
                    continue

                textos = [(await opcoes.nth(j).inner_text()).strip()
                          for j in range(await opcoes.count())]
                log.info("Opções encontradas: %s", textos)

                for nome in preferencia:
                    opcao = opcoes.filter(has_text=nome).first
                    if await opcao.count() == 0:
                        continue
                    if await opcao.get_attribute("aria-disabled") == "true":
                        log.info("'%s' está desactivada.", nome)
                        continue
                    await opcao.click()
                    log.info("Categoria escolhida: %s", nome)
                    return nome

                # este select não tinha a categoria: fecha e tenta o próximo
                await self.page.keyboard.press("Escape")

            log.info("Nenhuma categoria disponível.")
            return None
        except Exception:
            log.exception("Erro ao escolher categoria.")
            return None