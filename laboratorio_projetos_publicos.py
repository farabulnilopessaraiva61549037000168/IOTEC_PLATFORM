# ==========================================================
# LABORATÓRIO AUTOMÁTICO DE PROJETOS PÚBLICOS
# Versão inicial do gerador de projetos técnicos
# ==========================================================

import os
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
from docx import Document


# ==========================================================
# CONFIGURAÇÕES DO LABORATÓRIO
# ==========================================================

TITULO_PROJETO = "Programa Integrado de Saúde e Inclusão no Ambiente Escolar"
AUTOR = "Bruno Lopes"
ANO = datetime.now().year


# ==========================================================
# CRIAR ESTRUTURA DE PASTAS
# ==========================================================

def criar_pastas():

    pastas = [
        "LAB_PROJETOS_PUBLICOS",
        "LAB_PROJETOS_PUBLICOS/output",
        "LAB_PROJETOS_PUBLICOS/output/projetos",
        "LAB_PROJETOS_PUBLICOS/output/graficos"
    ]

    for pasta in pastas:
        if not os.path.exists(pasta):
            os.makedirs(pasta)


# ==========================================================
# REFERÊNCIAS CIENTÍFICAS
# ==========================================================

REFERENCIAS = [

"FREIRE, Paulo. Pedagogia da autonomia: saberes necessários à prática educativa. São Paulo: Paz e Terra, 1996.",

"VYGOTSKY, Lev S. A formação social da mente. São Paulo: Martins Fontes, 1998.",

"MARMOT, Michael. The health gap: the challenge of an unequal world. London: Bloomsbury, 2015.",

"ATTWOOD, Tony. The complete guide to Asperger’s syndrome. London: Jessica Kingsley Publishers, 2007.",

"BRASIL. Ministério da Saúde. Programa Saúde na Escola. Brasília, 2017.",

"WORLD HEALTH ORGANIZATION. Promoting health through schools. Geneva, 1997.",

"UNESCO. Education for inclusion and equity. Paris, 2020.",

"CARVALHO, Rosita Edler. Educação inclusiva. Porto Alegre: Mediação, 2004.",

"MELLO, Ana Maria S. R. Autismo: guia prático. São Paulo, 2007.",

"SILVA, Maria Odete E. Educação inclusiva: desafios e perspectivas. São Paulo: Cortez, 2012."
]


# ==========================================================
# SEÇÕES DO PROJETO
# ==========================================================

SECOES = {

"Introdução":
"""
A promoção da saúde no ambiente escolar constitui estratégia essencial
para o desenvolvimento integral de crianças e adolescentes. A escola
representa um espaço privilegiado para ações de prevenção, inclusão
e promoção da qualidade de vida.
""",

"Justificativa":
"""
O ambiente escolar reúne estudantes, professores e profissionais
da educação em um contexto social que influencia diretamente o
bem-estar físico e psicológico. Projetos de saúde escolar contribuem
para melhorar o desempenho educacional e fortalecer a inclusão.
""",

"Objetivos":
"""
Implementar um sistema integrado de monitoramento de saúde e inclusão
no ambiente escolar, com indicadores de bem-estar e estratégias de
intervenção educativa.
""",

"Metodologia":
"""
Serão utilizados questionários estruturados, análise estatística
e indicadores de bem-estar escolar. Os dados coletados serão
analisados para orientar intervenções pedagógicas e ações de
promoção da saúde.
""",

"Resultados Esperados":
"""
Espera-se melhoria do ambiente escolar, fortalecimento da inclusão,
melhor qualidade de vida para estudantes e profissionais da educação
e geração de dados úteis para políticas públicas educacionais.
"""
}


# ==========================================================
# MODELAGEM MATEMÁTICA
# ==========================================================

def gerar_dados_modelagem():

    L = 10
    k = 0.6
    x0 = 6

    x = np.linspace(0, 12, 100)

    y = L / (1 + np.exp(-k * (x - x0)))

    return x, y


# ==========================================================
# GERAR GRÁFICO
# ==========================================================

def gerar_grafico():

    x, y = gerar_dados_modelagem()

    plt.figure()

    plt.plot(x, y)

    plt.title("Projeção de Impacto do Projeto no Ambiente Escolar")

    plt.xlabel("Tempo (meses)")
    plt.ylabel("Índice de Bem-estar Escolar")

    caminho = "LAB_PROJETOS_PUBLICOS/output/graficos/impacto_projeto.png"

    plt.savefig(caminho)

    plt.close()

    return caminho


# ==========================================================
# GERAR DOCUMENTO DO PROJETO
# ==========================================================

def gerar_projeto():

    doc = Document()

    doc.add_heading(TITULO_PROJETO, 0)

    doc.add_paragraph(f"Autor: {AUTOR}")
    doc.add_paragraph(f"Ano: {ANO}")

    doc.add_page_break()

    for titulo, conteudo in SECOES.items():

        doc.add_heading(titulo, level=1)

        doc.add_paragraph(conteudo)

    grafico = gerar_grafico()

    doc.add_heading("Modelagem Matemática", level=1)

    doc.add_paragraph(
        "A figura abaixo apresenta uma projeção do impacto do programa "
        "ao longo do tempo no ambiente escolar."
    )

    doc.add_picture(grafico)

    doc.add_heading("Referências", level=1)

    for ref in REFERENCIAS:
        doc.add_paragraph(ref)

    caminho = "LAB_PROJETOS_PUBLICOS/output/projetos/projeto_gerado.docx"

    doc.save(caminho)

    print("Projeto gerado com sucesso!")
    print("Local:", caminho)


# ==========================================================
# EXECUÇÃO DO LABORATÓRIO
# ==========================================================

if __name__ == "__main__":

    print("Iniciando laboratório de projetos públicos...")

    criar_pastas()

    gerar_projeto()

    print("Processo finalizado.")