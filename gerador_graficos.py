import matplotlib.pyplot as plt
from modelagem import curva_impacto
import os

def gerar_grafico():

    x,y = curva_impacto()

    plt.figure()

    plt.plot(x,y)

    plt.title("Evolução do Impacto do Projeto")

    plt.xlabel("Meses")

    plt.ylabel("Índice de Bem-estar")

    if not os.path.exists("output/graficos"):
        os.makedirs("output/graficos")

    caminho = "output/graficos/impacto_projeto.png"

    plt.savefig(caminho)

    return caminho