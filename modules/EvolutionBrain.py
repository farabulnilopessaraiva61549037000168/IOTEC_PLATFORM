class EvolutionBrain:
    def define_identity(self, modules):
        sectors = set(m["sector"] for m in modules)
        if "Automação" in sectors:
            return "Automação Empresarial Inteligente"
        if "Inteligência de Dados" in sectors:
            return "Plataforma Analítica Adaptativa"
        if len(sectors) > 3:
            return "Núcleo Operacional Adaptativo"
        return "Sistema Técnico Especializado"
