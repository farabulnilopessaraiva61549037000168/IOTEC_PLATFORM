# ============================================================
# DIAGNÓSTICO ESTRATÉGICO DO SISTEMA / EMPRESA
# ============================================================

import os

class DiagnosticoEmpresa:

    def __init__(self, caminho_projeto):
        self.caminho = caminho_projeto
        self.relatorio = {
            "arquivos_python": 0,
            "tem_backend": False,
            "tem_interface": False,
            "tem_banco_dados": False,
            "tem_pagamento": False,
            "tem_api": False,
            "tem_automacao": False,
            "pontuacao": 0
        }

    def analisar(self):
        for root, dirs, files in os.walk(self.caminho):
            for file in files:
                if file.endswith(".py"):
                    self.relatorio["arquivos_python"] += 1

                    nome = file.lower()

                    if "app" in nome or "server" in nome:
                        self.relatorio["tem_backend"] = True

                    if "interface" in nome or "ui" in nome:
                        self.relatorio["tem_interface"] = True

                    if "db" in nome or "database" in nome:
                        self.relatorio["tem_banco_dados"] = True

                    if "payment" in nome or "pagamento" in nome:
                        self.relatorio["tem_pagamento"] = True

                    if "api" in nome:
                        self.relatorio["tem_api"] = True

                    if "auto" in nome or "bot" in nome:
                        self.relatorio["tem_automacao"] = True

        self.calcular_pontuacao()
        return self.relatorio

    def calcular_pontuacao(self):
        pontos = 0

        for chave, valor in self.relatorio.items():
            if isinstance(valor, bool) and valor:
                pontos += 1

        self.relatorio["pontuacao"] = pontos

    def mostrar_resultado(self):
        print("\n================ DIAGNÓSTICO =================\n")

        for k, v in self.relatorio.items():
            print(f"{k}: {v}")

        print("\n---------------------------------------------")

        if self.relatorio["pontuacao"] <= 2:
            print("🔴 Sistema ainda não pronto para monetização")
        elif self.relatorio["pontuacao"] <= 4:
            print("🟡 Sistema parcialmente pronto")
        else:
            print("🟢 Sistema com potencial de monetização")

        print("\n================================================\n")


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    caminho = input("Digite o caminho do seu projeto: ")

    diagnostico = DiagnosticoEmpresa(caminho)
    diagnostico.analisar()
    diagnostico.mostrar_resultado()