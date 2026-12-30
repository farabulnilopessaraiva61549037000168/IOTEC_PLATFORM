from app import create_app

class _MarketplaceVazio:
    def get_all(self):
        return []

class SistemaVitrine:
    modo = "vitrine_render"
    cnpj = "61.549.037/0001-68"
    ibge_bloqueio = "2305332"
    disparo_automatico = False
    lance_automatico = False

    def get_module(self, name):
        if name == "marketplace":
            return _MarketplaceVazio()
        return {}

app = create_app(SistemaVitrine())
