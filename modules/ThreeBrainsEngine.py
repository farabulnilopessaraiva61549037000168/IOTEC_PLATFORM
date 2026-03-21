class ThreeBrainsEngine:
    def __init__(self):
        self.tech = TechnicalBrain()
        self.commercial = CommercialBrain()
        self.evolution = EvolutionBrain()

    def run(self):
        print("\n🧠 ATIVANDO NÚCLEO DE INTELIGÊNCIA TRIPLA...\n")

        # Técnico
        print("[TECH] Escaneando capacidades...")
        modules = self.tech.scan_modules()
        print(f"[OK] {len(modules)} módulos detectados.")

        # Comercial
        print("\n[COMERCIAL] Interpretando valor econômico...")
        modules = self.commercial.classify(modules)

        # Evolutivo
        print("\n[EVOLUTION] Definindo identidade do núcleo...")
        identity = self.evolution.define_identity(modules)

        core_map = {
            "last_update": datetime.now().isoformat(),
            "identity": identity,
            "modules": modules
        }

        with open("core_map.json", "w", encoding="utf-8") as f:
            json.dump(core_map, f, indent=4, ensure_ascii=False)

        print("\n===================================")
        print("🌌 IDENTIDADE ATIVA DO NÚCLEO")
        print("===================================")
        print(f"Modo atual: {identity}")
        print("Mapa salvo em: core_map.json")
        print("===================================\n")
