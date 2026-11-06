import asyncio
import json
import os
import random
from playwright.async_api import async_playwright
from seleniumbase import SB
from dotenv import load_dotenv
from Login.loginPage import LoginPage
from Captcha.BypassCaptcha import tem_captcha, handleCaptcha

load_dotenv()
LOGIN_URL = os.getenv("LOGIN_URL")
USERNAME = os.getenv("VFS_USERNAME")
PASSWORD = os.getenv("PASSWORD")
CDP_URL = os.getenv("CDP_URL", "http://localhost:9222")
MAX_TENTATIVAS = 3


class Agente:
    """Aprende quanto tempo esperar depois do login (epsilon-greedy)."""
    ESPERAS = [2, 4, 6, 8]

    def __init__(self, ficheiro="agent_memoria.json", epsilon=0.2):
        self.ficheiro = ficheiro
        self.epsilon = epsilon
        self.mem = {str(e): {"ok": 0, "total": 0} for e in self.ESPERAS}
        if os.path.exists(ficheiro):
            with open(ficheiro, encoding="utf-8") as f:
                self.mem.update(json.load(f))

    def escolher_espera(self):
        if random.random() < self.epsilon:
            return random.choice(self.ESPERAS)

        def taxa(e):
            m = self.mem[str(e)]
            return m["ok"] / m["total"] if m["total"] else 0.5

        return max(self.ESPERAS, key=taxa)

    def aprender(self, espera, sucesso):
        m = self.mem[str(espera)]
        m["total"] += 1
        m["ok"] += int(sucesso)
        with open(self.ficheiro, "w", encoding="utf-8") as f:
            json.dump(self.mem, f, indent=2)


def login_ok(page):
    return "login" not in page.url.lower()


async def main(sb):
    if not all([LOGIN_URL, USERNAME, PASSWORD]):
        print("Faltam variáveis no .env (LOGIN_URL, VFS_USERNAME, PASSWORD).")
        return

    agente = Agente()
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        page = browser.contexts[0].pages[0]
        login = LoginPage(page)

        try:
            for tentativa in range(1, MAX_TENTATIVAS + 1):
                print(f"Tentativa {tentativa}")

                if await tem_captcha(page):
                    print("Captcha detectado.")
                    await asyncio.to_thread(handleCaptcha, sb)

                await login.fazer_login(USERNAME, PASSWORD)

                espera = agente.escolher_espera()
                await asyncio.sleep(espera)
                ok = login_ok(page)
                agente.aprender(espera, ok)
                print(f"espera={espera}s | url={page.url} | sucesso={ok}")

                if ok:
                    await page.screenshot(path="login_ok.png")
                    break
            else:
                print("Sem sucesso após todas as tentativas.")
                await page.screenshot(path="falhou.png")
        except Exception as erro:
            print("Ocorreu um erro inesperado:", erro)
            await page.screenshot(path="erro.png")


if __name__ == "__main__":
    with SB(uc=True, test=True, chromium_arg="--remote-debugging-port=9222") as sb:
        sb.activate_cdp_mode(LOGIN_URL)
        sb.sleep(3)
        asyncio.run(main(sb))