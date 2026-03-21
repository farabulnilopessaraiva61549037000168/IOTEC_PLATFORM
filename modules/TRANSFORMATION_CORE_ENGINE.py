# ==========================================================
# TRANSFORMATION_CORE_ENGINE.py
# Motor Polimórfico de Transformação do Núcleo IOTEC
# ==========================================================

import os
import importlib.util
from datetime import datetime

ROOT = os.getcwd()

IGNORED = ["__pycache__", ".git", ".venv", "venv"]

# ==========================================================
# REGISTRO CENTRAL
# ==========================================================

class CapabilityRegistry:

    def __init__(self):
        self.modules = {}

    def register(self, name, path, capabilities):
        self.modules[name] = {
            "path": path,
            "capabilities": capabilities,
            "loaded_at": datetime.now(),
            "status": "absorvido"
        }

    def summary(self):
        print("\n==============================")
        print("🧠 MAPA DE CAPACIDADES DO NÚCLEO")
        print("==============================\n")

        for name, data in self.modules.items():
            print(f"{name}")
            print(f"   Status: {data['status']}")
            print(f"   Capacidades: {data['capabilities']}")
            print()

# ==========================================================
# ANALISADOR DE MÓDULOS
# ==========================================================

class ModuleAnalyzer:

    KEYWORDS = {
        "data": "Análise de Dados",
        "ui": "Interface",
        "visual": "Visualização",
        "router": "Roteamento",
        "core": "Núcleo",
        "engine": "Processamento",
        "market": "Comercial",
        "sales": "Vendas",
        "ai": "Inteligência",
        "analysis": "Análise Técnica",
        "bio": "Bioquímica",
        "legal": "Jurídico",
        "finance": "Financeiro"
    }

    def analyze(self, filename):

        name = filename.lower()
        detected = []

        for key, value in self.KEYWORDS.items():
            if key in name:
                detected.append(value)

        if not detected:
            detected.append("Capacidade Geral")

        return detected

# ==========================================================
# MOTOR DE ABSORÇÃO
# ==========================================================

class TransformationEngine:

    def __init__(self):
        self.registry = CapabilityRegistry()
        self.analyzer = ModuleAnalyzer()

    def scan(self):

        print("\n🔎 Escaneando universo do núcleo...\n")

        for root, dirs, files in os.walk(ROOT):

            dirs[:] = [d for d in dirs if d not in IGNORED]

            for file in files:

                if not file.endswith(".py"):
                    continue

                if file == os.path.basename(__file__):
                    continue

                path = os.path.join(root, file)
                capabilities = self.analyzer.analyze(file)

                self.registry.register(
                    file.replace(".py", ""),
                    path,
                    capabilities
                )

        print("✅ Absorção concluída.")

    # ------------------------------------------------------

    def transform(self, demand):

        print("\n⚙️ Iniciando mutação operacional...\n")
        print(f"Demanda recebida: {demand}\n")

        activated = []

        for name, data in self.registry.modules.items():

            for cap in data["capabilities"]:
                if demand.lower() in cap.lower():
                    activated.append(name)

        if not activated:
            print("🧬 Núcleo assume forma GENERALISTA.")
        else:
            print("🧬 Forma assumida baseada na demanda:")
            for m in activated:
                print(f"   → {m}")

# ==========================================================
# CONSOLE DO NÚCLEO
# ==========================================================

def main():

    print("\n⚙️ Inicializando TRANSFORMATION CORE...\n")

    engine = TransformationEngine()

    engine.scan()
    engine.registry.summary()

    while True:

        demand = input("\n🎯 Qual necessidade do cliente? ('exit' para sair): ")

        if demand.lower() == "exit":
            print("\n🛑 Encerrando transformação.")
            break

        engine.transform(demand)

# ==========================================================

if __name__ == "__main__":
    main()
