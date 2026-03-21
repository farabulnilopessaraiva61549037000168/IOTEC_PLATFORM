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
