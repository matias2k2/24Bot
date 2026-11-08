import asyncio
import json
import os
import random
import time
from enum import Enum


class Resultado(Enum):
    OK = "ok"
    CREDENCIAIS = "credenciais"
    BLOQUEIO = "bloqueio"
    TIMEOUT = "timeout"


class Agente:
    """Decide quanto esperar, avalia o resultado e aprende com ele."""

    LIMITES = [2.5, 3.6, 6.4, 9.8]
    TEXTOS_CREDENCIAIS = ("invalid", "incorrect", "inválid", "incorret")
    TEXTOS_BLOQUEIO = ("too many", "blocked", "429", "access denied")

    def __init__(self, ficheiro="agent_memoria.json", intervalo=0.5):
        self.ficheiro = ficheiro
        self.intervalo = intervalo
        self.mem = {str(l): {"ok": 0, "falha": 0, "tempo_total": 0.0} for l in self.LIMITES}
        self._carregar()

    # --- memória ---
    def _carregar(self):
        if not os.path.exists(self.ficheiro):
            return
        try:
            with open(self.ficheiro, encoding="utf-8") as f:
                for k, v in json.load(f).items():
                    if k in self.mem:
                        self.mem[k].update(v)
        except (json.JSONDecodeError, OSError):
            pass  # memória corrompida: recomeça do zero

    def _guardar(self):
        tmp = self.ficheiro + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.mem, f, indent=2)
        os.replace(tmp, self.ficheiro)

    # --- decisão ---
    def escolher_limite(self):
        def amostra(l):
            m = self.mem[str(l)]
            return random.betavariate(m["ok"] + 1, m["falha"] + 1) - 0.01 * l
        return max(self.LIMITES, key=amostra)

    def aprender(self, limite, resultado, duracao):
        m = self.mem[str(limite)]
        m["ok" if resultado is Resultado.OK else "falha"] += 1
        m["tempo_total"] += duracao
        self._guardar()

    # --- avaliação ---
    async def avaliar(self, page, limite):
        inicio = time.monotonic()
        while (dur := time.monotonic() - inicio) < limite:
            if "login" not in page.url.lower():
                return Resultado.OK, dur
            texto = (await page.inner_text("body")).lower()
            if any(t in texto for t in self.TEXTOS_CREDENCIAIS):
                return Resultado.CREDENCIAIS, dur
            if any(t in texto for t in self.TEXTOS_BLOQUEIO):
                return Resultado.BLOQUEIO, dur
            await asyncio.sleep(self.intervalo)
        return Resultado.TIMEOUT, time.monotonic() - inicio

    # --- pausa entre tentativas ---
    @staticmethod
    def pausa(tentativa, resultado, base=3, teto=60):
        p = min(teto, base * 2 ** (tentativa - 1)) * random.uniform(0.7, 1.3)
        return p * 3 if resultado is Resultado.BLOQUEIO else p

    @staticmethod
    def deve_parar(resultado):
        return resultado in (Resultado.OK, Resultado.CREDENCIAIS)