from docx import Document
from estrutura_projeto import SECOES
from banco_referencias import REFERENCIAS
from gerador_graficos import gerar_grafico
from datetime import datetime
import os


class LaboratorioProjetos:

    def __init__(self):

        self.titulo = "Programa Integrado de Saúde e Inclusão no Ambiente Escolar"

        self.autor = "Bruno Lopes"

        self.ano = datetime.now().year


    def gerar_projeto(self):

        doc = Document()

        doc.add_heading(self.titulo,0)

        doc.add_paragraph(f"Autor: {self.autor}")

        doc.add_paragraph(f"Ano: {self.ano}")

        doc.add_page_break()


        for titulo,conteudo in SECOES.items():

            doc.add_heading(titulo,level=1)

            doc.add_paragraph(conteudo)


        grafico = gerar_grafico()

        doc.add_heading("Modelagem Matemática",level=1)

        doc.add_paragraph("A figura abaixo apresenta a projeção de impacto do projeto.")

        doc.add_picture(grafico)


        doc.add_heading("Referências",level=1)

        for ref in REFERENCIAS:

            doc.add_paragraph(ref)


        if not os.path.exists("output/projetos"):
            os.makedirs("output/projetos")

        caminho = "output/projetos/projeto_saude_escolar.docx"

        doc.save(caminho)

        print("Projeto gerado em:",caminho)



if __name__ == "__main__":

    lab = LaboratorioProjetos()

    lab.gerar_projeto()