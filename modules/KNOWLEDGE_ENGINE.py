# ============================================================
# IOTEC NÚCLEO — KNOWLEDGE ENGINE
# Inteligência Econômica Fundamentada
# ============================================================

from datetime import datetime
import json
import os

BASE_PATH = "nucleo/knowledge_core"
os.makedirs(BASE_PATH, exist_ok=True)


# ============================================================
# 1. Estrutura Conceitual
# ============================================================

class KnowledgeConcept:
    def __init__(self, author, concept, description, applications, variables):
        self.author = author
        self.concept = concept
        self.description = description
        self.applications = applications
        self.variables = variables
        self.created_at = datetime.utcnow().isoformat()

    def to_dict(self):
        return self.__dict__


# ============================================================
# 2. Biblioteca Inicial (Fundação Intelectual)
# ============================================================

FOUNDATIONAL_LIBRARY = [

    KnowledgeConcept(
        "Schumpeter",
        "destruicao_criativa",
        "Inovação substitui estruturas antigas gerando ciclos econômicos.",
        ["avaliar_inovacao", "risco_tecnologico"],
        ["taxa_inovacao", "entrada_concorrentes"]
    ),

    KnowledgeConcept(
        "Douglass North",
        "instituicoes_economicas",
        "Instituições reduzem incerteza e estruturam mercados.",
        ["analise_bancaria", "governanca"],
        ["estabilidade_regulatoria", "confiança_institucional"]
    ),

    KnowledgeConcept(
        "Frank Knight",
        "incerteza_real",
        "Diferença entre risco mensurável e incerteza verdadeira.",
        ["avaliacao_risco", "investimento"],
        ["volatilidade", "imprevisibilidade"]
    ),

    KnowledgeConcept(
        "Braudel",
        "economia_mundo",
        "Economia funciona em múltiplos centros simultâneos.",
        ["analise_global", "expansao_mercado"],
        ["multipolaridade", "fluxos_comerciais"]
    ),
]


# ============================================================
# 3. Persistência da Biblioteca
# ============================================================

def save_library():
    data = [c.to_dict() for c in FOUNDATIONAL_LIBRARY]

    with open(f"{BASE_PATH}/economic_knowledge.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_library():
    path = f"{BASE_PATH}/economic_knowledge.json"

    if not os.path.exists(path):
        save_library()

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# 4. Motor de Fundamentação
# ============================================================

class KnowledgeEngine:

    def __init__(self):
        self.knowledge = load_library()

    def search_concept(self, keyword):
        results = []

        for item in self.knowledge:
            if keyword.lower() in item["concept"].lower():
                results.append(item)

        return results

    def contextualize_ticket(self, ticket_value):
        """
        Interpreta crescimento do ticket com base conceitual.
        """

        interpretation = []

        if ticket_value > 0:
            interpretation.append("expansao_funcional_detectada")

        if ticket_value > 10000:
            interpretation.append("possivel_destruicao_criativa")

        if ticket_value > 50000:
            interpretation.append("fase_institucionalizacao")

        return {
            "ticket": ticket_value,
            "interpretação": interpretation,
            "fundamentação": [
                "Schumpeter",
                "North",
                "Knight"
            ]
        }


# ============================================================
# 5. Interface para Fluxo Bancário
# ============================================================

class InstitutionalReport:

    def __init__(self, engine):
        self.engine = engine

    def generate_summary(self, ticket_value):

        context = self.engine.contextualize_ticket(ticket_value)

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "economic_context": context,
            "message":
                "A plataforma demonstra evolução funcional mensurável "
                "com base em fundamentos econômicos reconhecidos.",
            "confidence_level": "institucional"
        }


# ============================================================
# 6. Inicialização Automática
# ============================================================

def bootstrap_knowledge_engine():
    print("[NÚCLEO] Inicializando Knowledge Engine...")
    save_library()
    engine = KnowledgeEngine()
    print("[NÚCLEO] Base intelectual carregada.")
    return engine


# ============================================================
# TESTE LOCAL
# ============================================================

if __name__ == "__main__":
    engine = bootstrap_knowledge_engine()

    report = InstitutionalReport(engine)
    resultado = report.generate_summary(ticket_value=25000)

    print(json.dumps(resultado, indent=4, ensure_ascii=False))
