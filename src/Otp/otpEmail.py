import email
import imaplib
import re
import time


class OtpEmail:
    """Lê o OTP da caixa de entrada via IMAP (ligação única e reutilizada)."""
    PADRAO = re.compile(r"\b(\d{6})\b")  # ajusta se o código tiver outro tamanho

    def __init__(self, utilizador, app_password, remetente=None, host="imap.gmail.com"):
        self.utilizador = utilizador
        self.app_password = app_password
        self.remetente = remetente
        self.host = host
        self.m = None

    def conectar(self):
        self.m = imaplib.IMAP4_SSL(self.host)
        self.m.login(self.utilizador, self.app_password.replace(" ", "").strip())
        self.m.select("INBOX")

    def _garantir_ligacao(self):
        if self.m is None:
            self.conectar()

    def ultimo_uid(self) -> int:
        """Chama ANTES do login, para ignorar e-mails antigos."""
        self._garantir_ligacao()
        try:
            self.m.noop()
            _, d = self.m.status("INBOX", "(UIDNEXT)")
        except (imaplib.IMAP4.abort, OSError):
            self.conectar()
            _, d = self.m.status("INBOX", "(UIDNEXT)")
        return int(re.search(rb"UIDNEXT (\d+)", d[0]).group(1)) - 1

    def esperar_otp(self, apos_uid, timeout=90, intervalo=1):
        self._garantir_ligacao()
        fim = time.monotonic() + timeout
        while time.monotonic() < fim:
            try:
                self.m.noop()
                crit = ["UID", f"{apos_uid + 1}:*"]
                if self.remetente:
                    crit += ["FROM", self.remetente]
                _, d = self.m.uid("search", None, *crit)
                ids = [int(i) for i in d[0].split() if int(i) > apos_uid]
                for uid in reversed(ids):
                    _, dados = self.m.uid("fetch", str(uid), "(RFC822)")
                    msg = email.message_from_bytes(dados[0][1])
                    achado = self.PADRAO.search(self._corpo(msg))
                    if achado:
                        return achado.group(1)
            except (imaplib.IMAP4.abort, OSError):
                self.conectar()  # religa se a ligação cair
            time.sleep(intervalo)
        return None

    @staticmethod
    def _corpo(msg) -> str:
        texto = ""
        for parte in msg.walk():
            if parte.get_content_type() in ("text/plain", "text/html"):
                bruto = (parte.get_payload(decode=True) or b"").decode(
                    parte.get_content_charset() or "utf-8", "ignore"
                )
                texto += re.sub(r"<[^>]+>", " ", bruto)
        return texto

    def fechar(self):
        try:
            if self.m:
                self.m.logout()
        except Exception:
            pass
        self.m = None