# ==========================================================
# LABORATÓRIO DE PROJETOS PÚBLICOS
# Prototype Engine
# ==========================================================

import os
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt
from docx import Document


# ==========================================================
# CLIENT INTENT ENGINE
# ==========================================================

def analisar_pedido(area, objetivo, nivel_usuario):

    parametros = {
        "area": area,
        "objetivo": objetivo,
        "nivel_usuario": nivel_usuario
    }

    return parametros


# ==========================================================
# PROJECT LEVEL CLASSIFIER
# ==========================================================

def classificar_nivel(nivel_usuario):

    niveis = {
        "iniciante": ("Relatório básico", 15),
        "profissional": ("Projeto técnico", 30),
        "academico": ("Estudo científico", 60),
        "pesquisa": ("Dissertação ou tese", 120)
    }

    return niveis.get(nivel_usuario, ("Projeto técnico", 30))


# ==========================================================
# USER ADAPTATION ENGINE
# ==========================================================

def adaptar_linguagem(nivel):

    if nivel == "iniciante":
        estilo = "linguagem simples"
    elif nivel == "profissional":
        estilo = "linguagem técnica"
    else:
        estilo = "linguagem científica"

    return estilo


# ==========================================================
# CREDIBILITY ENGINE
# ==========================================================

REFERENCIAS = [

"FREIRE, Paulo. Pedagogia da autonomia. São Paulo: Paz e Terra, 1996.",
"VYGOTSKY, Lev S. A formação social da mente. São Paulo: Martins Fontes, 1998.",
"MARMOT, Michael. The health gap. London: Bloomsbury, 2015.",
"BRASIL. Programa Saúde na Escola. Brasília, 2017.",
"WORLD HEALTH ORGANIZATION. Promoting health through schools. Geneva, 1997."
]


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
# GERADOR DE GRÁFICO
# ==========================================================

def gerar_grafico():

    x, y = gerar_dados_modelagem()

    plt.figure()
    plt.plot(x, y)

    plt.title("Impacto do Projeto ao Longo do Tempo")
    plt.xlabel("Meses")
    plt.ylabel("Índice de Impacto")

    caminho = "grafico_impacto.png"

    plt.savefig(caminho)
    plt.close()

    return caminho


# ==========================================================
# PUBLIC POLICY WRITER
# ==========================================================

def gerar_secoes(area):

    secoes = {

        "Introdução":
        f"O presente projeto aborda o tema {area}, propondo "
        "estratégias de intervenção baseadas em evidências científicas.",

        "Justificativa":
        "A necessidade de políticas públicas eficazes exige "
        "planejamento técnico, análise de dados e embasamento científico.",

        "Metodologia":
        "O projeto utiliza coleta de dados, análise estatística "
        "e indicadores de impacto social.",

        "Resultados Esperados":
        "Espera-se melhoria significativa nos indicadores do setor "
        "analisado e maior eficiência das políticas públicas."
    }

    return secoes


# ==========================================================
# REPORT GENERATOR
# ==========================================================

def gerar_documento(titulo, autor, secoes):

    doc = Document()

    doc.add_heading(titulo, 0)

    doc.add_paragraph(f"Autor: {autor}")
    doc.add_paragraph(f"Ano: {datetime.now().year}")

    doc.add_page_break()

    for titulo_secao, conteudo in secoes.items():

        doc.add_heading(titulo_secao, level=1)
        doc.add_paragraph(conteudo)

    grafico = gerar_grafico()

    doc.add_heading("Modelagem Matemática", level=1)

    doc.add_paragraph(
        "A figura abaixo representa a projeção de impacto do projeto."
    )

    doc.add_picture(grafico)

    doc.add_heading("Referências", level=1)

    for ref in REFERENCIAS:
        doc.add_paragraph(ref)

    arquivo = "projeto_gerado.docx"

    doc.save(arquivo)

    print("Projeto criado:", arquivo)


# ==========================================================
# LAB ENGINE
# ==========================================================

def executar_laboratorio():

    print("LABORATÓRIO DE PROJETOS INICIADO")

    pedido = analisar_pedido(
        area="Saúde Pública no Ambiente Escolar",
        objetivo="Projeto de intervenção",
        nivel_usuario="profissional"
    )

    tipo_projeto, paginas = classificar_nivel(pedido["nivel_usuario"])

    estilo = adaptar_linguagem(pedido["nivel_usuario"])

    print("Tipo de projeto:", tipo_projeto)
    print("Estimativa de páginas:", paginas)
    print("Estilo:", estilo)

    secoes = gerar_secoes(pedido["area"])

    gerar_documento(
        titulo="Programa Integrado de Saúde Escolar",
        autor="Bruno Lopes",
        secoes=secoes
    )


# ==========================================================
# EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    executar_laboratorio()