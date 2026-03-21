# ============================================
# raban_engine.py
# Relatório de Avaliação Bancária Automática do Núcleo
# IOTEC / NÚCLEO CENTRAL
# ============================================

from dataclasses import dataclass, asdict
from datetime import datetime
import json

# --------------------------------------------
# 1. CONFIGURAÇÃO DO PRODUTO
# --------------------------------------------

@dataclass
class ProdutoNucleo:
    nome: str
    categoria: str
    ticket_medio_usd: float
    clientes_estimados: int
    recorrencia_mensal: bool = True


# --------------------------------------------
# 2. BENCHMARK GLOBAL (TABELA DE MERCADO)
# --------------------------------------------

TABELA_MERCADO = {
    "SaaS_Analitico": (1000, 5000),
    "Enterprise_AI": (10000, 50000),
    "Institucional_Strategic": (100000, 500000)
}


def avaliar_posicionamento(ticket):
    for categoria, faixa in TABELA_MERCADO.items():
        if faixa[0] <= ticket <= faixa[1]:
            return categoria
    return "Fora_da_faixa"


# --------------------------------------------
# 3. ESCALABILIDADE
# --------------------------------------------

def calcular_escalabilidade(clientes):
    if clientes < 10:
        return "Inicial"
    elif clientes < 100:
        return "Escalável"
    else:
        return "Alta Escala"


# --------------------------------------------
# 4. PROJEÇÃO FINANCEIRA
# --------------------------------------------

def projecao_receita(ticket, clientes):
    mensal = ticket * clientes
    anual = mensal * 12
    return {
        "receita_mensal_usd": mensal,
        "receita_anual_usd": anual
    }


# --------------------------------------------
# 5. ÍNDICE DE PREVISIBILIDADE (IPN)
# --------------------------------------------

def calcular_ipn(recorrente, clientes):
    base = 0.5

    if recorrente:
        base += 0.25

    if clientes > 20:
        base += 0.07

    if clientes > 100:
        base += 0.08

    return round(min(base, 0.95), 2)


# --------------------------------------------
# 6. SIMULAÇÃO MENTAL DO GERENTE
# --------------------------------------------

def perguntas_gerente(produto, receita_anual):
    avaliacao = []

    if receita_anual > 100000:
        avaliacao.append("Modelo economicamente relevante")

    if produto.recorrencia_mensal:
        avaliacao.append("Receita previsível")

    if produto.ticket_medio_usd >= 10000:
        avaliacao.append("Posicionamento enterprise")

    avaliacao.append("Estrutura analisável institucionalmente")

    return avaliacao


# --------------------------------------------
# 7. RELATÓRIO FINAL
# --------------------------------------------

def gerar_relatorio(produto: ProdutoNucleo):

    benchmark = avaliar_posicionamento(produto.ticket_medio_usd)
    escala = calcular_escalabilidade(produto.clientes_estimados)
    receita = projecao_receita(
        produto.ticket_medio_usd,
        produto.clientes_estimados
    )

    ipn = calcular_ipn(
        produto.recorrencia_mensal,
        produto.clientes_estimados
    )

    pensamento_gerente = perguntas_gerente(
        produto,
        receita["receita_anual_usd"]
    )

    relatorio = {
        "data": datetime.utcnow().isoformat(),
        "produto": asdict(produto),
        "benchmark_global": benchmark,
        "escala_operacional": escala,
        "projecoes": receita,
        "indice_previsibilidade_negocio": ipn,
        "avaliacao_bancaria_simulada": pensamento_gerente
    }

    return relatorio


# --------------------------------------------
# 8. EXPORTAÇÃO AUTOMÁTICA
# --------------------------------------------

def salvar_relatorio(relatorio, caminho="relatorio_raban.json"):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, indent=4, ensure_ascii=False)


# --------------------------------------------
# EXECUÇÃO DIRETA (TESTE DO NÚCLEO)
# --------------------------------------------

if __name__ == "__main__":

    produto = ProdutoNucleo(
        nome="Núcleo Estratégico IOTEC",
        categoria="Plataforma Analítica Institucional",
        ticket_medio_usd=15000,
        clientes_estimados=25
    )

    relatorio = gerar_relatorio(produto)
    salvar_relatorio(relatorio)

    print("✅ Relatório Bancário Automático Gerado.")
