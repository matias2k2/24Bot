import asyncio
import logging
import time
from enum import Enum

from Otp.otpEmail import OtpEmail
from Otp.otpPage import OtpPage

log = logging.getLogger("agente_otp")


class ResultadoOtp(Enum):
    OK = "ok"
    NAO_APARECEU = "pagina_otp_nao_apareceu"
    SEM_EMAIL = "otp_nao_chegou"
    CAPTCHA = "captcha_por_resolver"
    REJEITADO = "otp_rejeitado"


class AgenteOtp:
    """Responsável por todo o fluxo do OTP: observar, decidir, agir, verificar."""

    def __init__(self, otp_email: OtpEmail, otp_page: OtpPage, page,
                 max_tentativas=3, captcha_cb=None):
        self.email = otp_email
        self.otp_page = otp_page
        self.page = page
        self.max_tentativas = max_tentativas
        self.captcha_cb = captcha_cb      # async callable, opcional
        self.atrasos = []                 # tempos reais de chegada do e-mail

    # NOVO: chama o teu tem_captcha/handleCaptcha sem nunca rebentar
    async def _captcha(self):
        if not self.captcha_cb:
            return
        try:
            await self.captcha_cb()
        except Exception:
            log.exception("Erro ao tratar captcha.")

    # ---------- chamar ANTES do login ----------
    async def preparar(self) -> int:
        return await asyncio.to_thread(self.email.ultimo_uid)

    # ---------- chamar DEPOIS do login ----------
    async def resolver(self, uid: int) -> ResultadoOtp:
        await self._captcha()                                  # NOVO
        if not await self.otp_page.visivel(timeout=13000):
            await self._captcha()                              # NOVO
            if not await self.otp_page.visivel(timeout=13000): # NOVO
                log.warning("Página do OTP não apareceu.")
                return ResultadoOtp.NAO_APARECEU

        ultimo = ResultadoOtp.SEM_EMAIL
        for t in range(1, self.max_tentativas + 1):
            # 1. observar: esperar o e-mail (timeout aprendido)
            espera = self._timeout()
            inicio = time.monotonic()
            codigo = await asyncio.to_thread(self.email.esperar_otp, uid, espera)

            if not codigo:
                log.warning("Tentativa %d: OTP não chegou em %ds.", t, espera)
                ultimo = ResultadoOtp.SEM_EMAIL
                uid = await self.preparar()      # novo marco antes de reenviar
                await self._reenviar()
                continue

            self.atrasos.append(time.monotonic() - inicio)
            log.info("Tentativa %d: OTP recebido, a preencher.", t)

            await self._captcha()                              # NOVO

            # 2. agir: preencher e submeter
            if not await self.otp_page.preencher(codigo):
                # botão desativado: normalmente o Turnstile
                if self.captcha_cb:
                    await self.captcha_cb()
                    if await self.otp_page.botao.is_enabled():
                        await self.otp_page.botao.click()
                    else:
                        return ResultadoOtp.CAPTCHA
                else:
                    return ResultadoOtp.CAPTCHA

            # 3. verificar o resultado
            if await self._sucesso():
                log.info("OTP aceite.")
                return ResultadoOtp.OK

            # NOVO: antes de dar como rejeitado, vê se foi um captcha a bloquear
            await self._captcha()
            try:
                if await self.otp_page.botao.is_enabled():
                    await self.otp_page.botao.click()
                    if await self._sucesso():
                        log.info("OTP aceite (depois do captcha).")
                        return ResultadoOtp.OK
            except Exception:
                pass

            log.warning("Tentativa %d: OTP rejeitado/expirado.", t)
            ultimo = ResultadoOtp.REJEITADO
            uid = await self.preparar()
            await self._reenviar()

        return ultimo

    # ---------- auxiliares ----------
    def _timeout(self) -> int:
        """Aprende com os atrasos anteriores (mínimo 45s, máximo 120s)."""
        if not self.atrasos:
            return 90
        return int(max(45, min(120, max(self.atrasos[-5:]) * 2 + 15)))

    async def _sucesso(self) -> bool:
        """Sucesso = o campo do OTP desaparece (a página avançou)."""
        try:
            await self.otp_page.campo.wait_for(state="hidden", timeout=15000)
            return True
        except Exception:
            return False

    async def _reenviar(self):
        """Clica em 'Resend OTP' se existir."""
        try:
            link = self.page.get_by_text(
                __import__("re").compile(r"resend", __import__("re").I)
            ).first
            await link.click(timeout=5000)
            log.info("Pedido de reenvio do OTP.")
        except Exception:
            log.info("Sem botão de reenvio disponível.")