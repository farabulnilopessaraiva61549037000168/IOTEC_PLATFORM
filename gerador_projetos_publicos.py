# ==========================================================
# MOTOR DE GERAÇÃO DE PROJETOS PÚBLICOS
# Plataforma de Produção de Projetos de Saúde Escolar
# ==========================================================

from datetime import datetime
from docx import Document
import os


class MotorProjetosPublicos:

    def __init__(self):
        self.titulo = "Programa Integrado de Saúde e Inclusão no Ambiente Escolar"
        self.autor = "Bruno Lopes"
        self.data = datetime.now().strftime("%Y")
        self.secoes = []

    # ------------------------------------------------------
    # Registrar seção do projeto
    # ------------------------------------------------------

    def adicionar_secao(self, titulo, conteudo):

        self.secoes.append({
            "titulo": titulo,
            "conteudo": conteudo
        })

    # ------------------------------------------------------
    # Gerar documento
    # ------------------------------------------------------

    def gerar_documento(self):

        doc = Document()

        # Capa
        doc.add_heading(self.titulo, 0)
        doc.add_paragraph(f"Autor: {self.autor}")
        doc.add_paragraph(f"Ano: {self.data}")
        doc.add_page_break()

        # Conteúdo
        for secao in self.secoes:

            doc.add_heading(secao["titulo"], level=1)
            doc.add_paragraph(secao["conteudo"])
            doc.add_paragraph("")

        # Salvar
        nome_arquivo = "PROJETO_SAUDE_ESCOLAR.docx"
        doc.save(nome_arquivo)

        print(f"Projeto gerado: {nome_arquivo}")


# ==========================================================
# EXECUÇÃO DO MOTOR
# ==========================================================

if __name__ == "__main__":

    motor = MotorProjetosPublicos()

    motor.adicionar_secao(
        "Introdução",
        "A promoção da saúde no ambiente escolar constitui estratégia "
        "fundamental para o desenvolvimento integral de crianças e adolescentes."
    )

    motor.adicionar_secao(
        "Justificativa",
        "A escola representa um espaço privilegiado para a implementação "
        "de políticas públicas voltadas à promoção da saúde e inclusão social."
    )

    motor.adicionar_secao(
        "Objetivos",
        "Implementar um sistema de monitoramento e promoção da saúde "
        "no ambiente escolar."
    )

    motor.adicionar_secao(
        "Metodologia",
        "O projeto utilizará coleta de dados, análise estatística e "
        "indicadores de bem-estar escolar."
    )

    motor.adicionar_secao(
        "Resultados Esperados",
        "Espera-se melhoria do ambiente escolar e maior qualidade de vida "
        "para alunos e profissionais da educação."
    )

    motor.gerar_documento()