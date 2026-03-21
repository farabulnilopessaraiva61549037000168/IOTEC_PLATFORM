import os
import json
from pathlib import Path
from datetime import datetime


BASE = Path.cwd()
MODULES = BASE / "modules"
MARKET = BASE / "marketplace"

MARKET.mkdir(exist_ok=True)


# =====================================================
# SETORES ECONÔMICOS
# =====================================================

SETORES = {
    "financeiro": ["finance", "payment", "invoice", "bank"],
    "juridico": ["audit", "legal", "process", "compliance"],
    "saude": ["health", "medical", "diagnostic"],
    "educacao": ["education", "learning", "training"],
    "marketing": ["lead", "sales", "marketing", "client"],
    "industrial": ["iot", "sensor", "automation"],
    "dados_ia": ["ai", "data", "analysis", "predict"]
}


# =====================================================
# DETECTOR DE SETOR
# =====================================================

def detectar_setor(nome_modulo):

    nome = nome_modulo.lower()

    for setor, palavras in SETORES.items():
        for palavra in palavras:
            if palavra in nome:
                return setor

    return "geral"


# =====================================================
# TEXTO COMERCIAL INTELIGENTE
# =====================================================

def gerar_descricao(nome, setor):

    return f"""
MÓDULO: {nome}
SETOR: {setor.upper()}

VISÃO GERAL
Este módulo integra inteligência operacional avançada
da plataforma IOTEC, oferecendo automação estratégica
e suporte decisório especializado.

APLICAÇÃO PROFISSIONAL
Projetado para profissionais do setor {setor},
o sistema atua como assistente tecnológico ativo,
reduzindo tempo operacional e ampliando resultados.

BENEFÍCIOS
• Automação inteligente
• Análise operacional contínua
• Apoio estratégico
• Escalabilidade empresarial
"""


def gerar_treinamento(nome):

    return f"""
AMBIENTE DE TREINAMENTO — {nome}

1. O módulo responde a comandos estruturados.
2. Evite entradas ambíguas.
3. Utilize o sistema como parceiro operacional.
4. Resultados são progressivamente otimizados.

Fluxo recomendado:
Entrada → Processamento → Análise → Decisão.
"""


def gerar_catalogo(nome, setor):

    return f"""
CATÁLOGO PROFISSIONAL — IOTEC PLATFORM

Produto: {nome}
Especialidade: {setor}

Este módulo compõe o ecossistema tecnológico IOTEC,
desenvolvido para integração empresarial avançada.

Inclui:
✓ Inteligência aplicada
✓ Operação assistida
✓ Integração modular
✓ Expansão sob demanda

Licenciamento disponível por setor ou completo.
"""


# =====================================================
# PROCESSADOR COMERCIAL
# =====================================================

def processar_modulos():

    print("\n[COMERCIAL] Iniciando classificação inteligente...\n")

    contador = 0
    setores_contagem = {}

    for file in MODULES.glob("*.py"):

        nome = file.stem
        setor = detectar_setor(nome)

        setores_contagem[setor] = setores_contagem.get(setor, 0) + 1

        destino = MARKET / setor / nome
        destino.mkdir(parents=True, exist_ok=True)

        # Arquivos comerciais
        (destino / "descricao_tecnica.txt").write_text(
            gerar_descricao(nome, setor), encoding="utf-8"
        )

        (destino / "treinamento.txt").write_text(
            gerar_treinamento(nome), encoding="utf-8"
        )

        (destino / "catalogo.txt").write_text(
            gerar_catalogo(nome, setor), encoding="utf-8"
        )

        info = {
            "modulo": nome,
            "setor": setor,
            "data_indexacao": str(datetime.now())
        }

        (destino / "setor.json").write_text(
            json.dumps(info, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

        contador += 1

    print(f"✅ {contador} módulos classificados.\n")

    print("📊 SETORES MAIS ATIVOS:")
    ranking = sorted(setores_contagem.items(),
                     key=lambda x: x[1],
                     reverse=True)

    for setor, qtd in ranking:
        print(f"{setor.upper()} → {qtd} módulos")

    print("\n🚀 Núcleo comercial atualizado.")


# =====================================================
# START
# =====================================================

if __name__ == "__main__":
    processar_modulos()
