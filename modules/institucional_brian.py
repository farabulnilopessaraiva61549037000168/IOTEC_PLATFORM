# institucional_brian.py
# Núcleo Institucional Brian
# Biblioteca histórico-econômica e motor institucional

from datetime import datetime

class InstitutionalBrian:

    def __init__(self):
        self.loaded_at = datetime.now()
        self.economic_schools = self._load_economic_schools()
        self.historical_cases = self._load_historical_cases()
        self.multipolar_agents = self._load_multipolar_agents()

    # -------------------------
    # BASE TEÓRICA
    # -------------------------
    def _load_economic_schools(self):
        return {
            "classica": "eficiência de mercado e produtividade",
            "keynesiana": "estabilidade macroeconômica e demanda",
            "austriaca": "empreendedorismo e descentralização",
            "institucionalista": "governança e regras sociais",
            "inovacao": "tecnologia como motor econômico"
        }

    # -------------------------
    # CASOS HISTÓRICOS
    # -------------------------
    def _load_historical_cases(self):
        return [
            "industrializacao_seculo_XIX",
            "expansao_ferroviaria",
            "regulacao_antitruste",
            "revolucao_digital",
            "economia_plataformas"
        ]

    # -------------------------
    # MULTIPOLARIDADE
    # -------------------------
    def _load_multipolar_agents(self):
        return [
            "governos",
            "bancos",
            "fundos_investimento",
            "empresas_tecnologicas",
            "mercados_consumidores"
        ]

    # -------------------------
    # ANÁLISE INSTITUCIONAL
    # -------------------------
    def institutional_analysis(self, scenario):
        return {
            "scenario": scenario,
            "perspectivas": list(self.economic_schools.keys()),
            "atores_multipolares": self.multipolar_agents,
            "timestamp": datetime.now().isoformat()
        }

    # -------------------------
    # DISCURSO ADAPTATIVO
    # -------------------------
    def institutional_language(self, audience):

        tones = {
            "banco": "ênfase em previsibilidade, risco controlado e retorno sustentável.",
            "investidor": "ênfase em crescimento escalável e vantagem competitiva.",
            "governo": "ênfase em impacto estrutural e eficiência pública.",
            "empresa": "ênfase em otimização operacional e inovação."
        }

        return tones.get(audience, "linguagem institucional neutra.")

# Execução direta
if __name__ == "__main__":
    brian = InstitutionalBrian()

    print("Institucional Brian ativo.")
    print(brian.institutional_analysis("avaliacao_plataforma"))
    print(brian.institutional_language("banco"))
