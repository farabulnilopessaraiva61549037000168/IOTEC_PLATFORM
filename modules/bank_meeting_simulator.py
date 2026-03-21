# ======================================================
# bank_meeting_simulator.py
# Simulador Institucional de Reuniões Bancárias
# Conectado ao Hub Angular
# ======================================================

from flask import Flask, jsonify
from datetime import datetime
import json
import os

from raban_engine import gerar_relatorio, ProdutoNucleo

app = Flask(__name__)

# ------------------------------------------------------
# 1. CARREGAR RELATÓRIO DO NÚCLEO
# ------------------------------------------------------

RELATORIO_PATH = "relatorio_raban.json"


def carregar_relatorio():
    if os.path.exists(RELATORIO_PATH):
        with open(RELATORIO_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


# ------------------------------------------------------
# 2. PERGUNTAS MENTAIS DO GERENTE
# ------------------------------------------------------

def gerar_perguntas(relatorio):

    return [
        {
            "pergunta": "Qual o modelo de receita da plataforma?",
            "resposta": f"Receita recorrente estimada em "
                         f"${relatorio['projecoes']['receita_mensal_usd']}/mês."
        },
        {
            "pergunta": "O negócio é escalável?",
            "resposta": f"Escala operacional classificada como "
                         f"{relatorio['escala_operacional']}."
        },
        {
            "pergunta": "Existe previsibilidade financeira?",
            "resposta": f"Índice IPN calculado em "
                         f"{relatorio['indice_previsibilidade_negocio']}."
        },
        {
            "pergunta": "Qual posicionamento de mercado?",
            "resposta": f"Categoria global: "
                         f"{relatorio['benchmark_global']}."
        },
        {
            "pergunta": "Por que investir nesta plataforma?",
            "resposta":
                "O núcleo entrega análise estratégica automatizada, "
                "redução de risco decisório e inteligência institucional."
        }
    ]


# ------------------------------------------------------
# 3. SIMULAÇÃO DE REUNIÃO
# ------------------------------------------------------

@app.route("/api/meeting/start", methods=["GET"])
def iniciar_reuniao():

    relatorio = carregar_relatorio()

    if not relatorio:
        return jsonify({"erro": "Relatório não encontrado"}), 404

    perguntas = gerar_perguntas(relatorio)

    reuniao = {
        "status": "ativa",
        "inicio": datetime.utcnow().isoformat(),
        "modo": "institucional_assistido",
        "dialogo": perguntas
    }

    return jsonify(reuniao)


# ------------------------------------------------------
# 4. DASHBOARD SUMMARY (ANGULAR)
# ------------------------------------------------------

@app.route("/api/meeting/summary", methods=["GET"])
def resumo_reuniao():

    relatorio = carregar_relatorio()

    if not relatorio:
        return jsonify({"erro": "Sem dados"}), 404

    resumo = {
        "produto": relatorio["produto"]["nome"],
        "receita_anual": relatorio["projecoes"]["receita_anual_usd"],
        "ipn": relatorio["indice_previsibilidade_negocio"],
        "escala": relatorio["escala_operacional"],
        "avaliacao": relatorio["avaliacao_bancaria_simulada"]
    }

    return jsonify(resumo)


# ------------------------------------------------------
# 5. HEALTH CHECK
# ------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "nucleo_operacional"})


# ------------------------------------------------------
# EXECUÇÃO
# ------------------------------------------------------

if __name__ == "__main__":
    print("🚀 Simulador de Reunião Bancária iniciado")
    app.run(host="0.0.0.0", port=5050)
