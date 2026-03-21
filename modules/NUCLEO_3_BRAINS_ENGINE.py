"""
====================================================
 IOTEC — NÚCLEO 3 BRAINS ENGINE
 Cérebro Técnico | Comercial | Evolutivo
====================================================
"""

import os
import json
from pathlib import Path
from datetime import datetime


# ==================================================
# BASE DO NÚCLEO
# ==================================================

CORE_PATH = Path(".")
MAP_PATH = Path("core_map.json")


# ==================================================
# CÉREBRO TÉCNICO
# ==================================================

class TechnicalBrain:

    def scan_modules(self):
        modules = []

        for file in CORE_PATH.glob("*.py"):
            if file.name != os.path.basename(__file__):
                modules.append({
                    "name": file.stem,
                    "type": "python_module",
                    "last_update": datetime.fromtimestamp(
                        file.stat().st_mtime
                    ).isoformat()
                })

        return modules


# ==================================================
# CÉREBRO COMERCIAL
# ==================================================

class CommercialBrain:

    KEYWORDS = {
        "dados": "Inteligência de Dados",
        "audit": "Governança",
        "finance": "Financeiro",
        "core": "Infraestrutura",
        "ui": "Interface",
        "market": "Comercial",
        "auto": "Automação",
        "ai": "Inteligência Artificial"
    }

    def classify(self, modules):

        for module in modules:
            name = module["name"].lower()
            sector = "Geral"

            for key, value in self.KEYWORDS.items():
                if key in name:
                    sector = value
                    break

            module["sector"] = sector

        return modules


# ==================================================
# CÉREBRO EVOLUTIVO
# ==================================================

class EvolutionBrain:

    def define_identity(self, modules):

        sectors = set([m["sector"] for m in modules])

        if "Automação" in sectors:
            return "Automação Empresarial Inteligente"

        if "Inteligência de Dados" in sectors:
            return "Plataforma Analítica Adaptativa"

        if len(sectors) > 3:
            return "Núcleo Operacional Adaptativo"

        return "Sistema Técnico Especializado"


# ==================================================
# MOTOR CENTRAL
# ==================================================

class ThreeBrainsEngine:

    def __init__(self):
        self.tech = TechnicalBrain()
        self.commercial = CommercialBrain()
        self.evolution = EvolutionBrain()

    def run(self):

        print("\n🧠 ATIVANDO NÚCLEO DE INTELIGÊNCIA TRIPLA...\n")

        # 1 — técnico
        print("[TECH] Escaneando capacidades...")
        modules = self.tech.scan_modules()
        print(f"[OK] {len(modules)} módulos detectados.")

        # 2 — comercial
        print("\n[COMERCIAL] Interpretando valor econômico...")
        modules = self.commercial.classify(modules)

        # 3 — evolutivo
        print("\n[EVOLUTION] Definindo identidade do núcleo...")
        identity = self.evolution.define_identity(modules)

        core_map = {
            "last_update": datetime.now().isoformat(),
            "identity": identity,
            "modules": modules
        }

        with open(MAP_PATH, "w", encoding="utf-8") as f:
            json.dump(core_map, f, indent=4, ensure_ascii=False)

        print("\n===================================")
        print("🌌 IDENTIDADE ATIVA DO NÚCLEO")
        print("===================================")
        print(f"Modo atual: {identity}")
        print("Mapa salvo em: core_map.json")
        print("===================================\n")


# ==================================================
# INTERFACE TERMINAL (META CONSOLE)
# ==================================================

def menu():

    engine = ThreeBrainsEngine()

    while True:
        print("""
==============================
🧠 META-CONSOLE DO NÚCLEO
==============================

1 - Executar análise completa
2 - Mostrar mapa atual
0 - Sair
""")

        cmd = input("Comando: ")

        if cmd == "1":
            engine.run()

        elif cmd == "2":
            if MAP_PATH.exists():
                with open(MAP_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)

                print("\n📊 IDENTIDADE:", data["identity"])
                print("Módulos:", len(data["modules"]))
            else:
                print("Mapa ainda não criado.")

        elif cmd == "0":
            print("Encerrando Meta-Console.")
            break


# ==================================================

if __name__ == "__main__":
    menu()
