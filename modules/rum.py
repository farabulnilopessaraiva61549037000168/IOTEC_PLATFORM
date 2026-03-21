# rum.py
# Botão de ligar do Núcleo: inicia automaticamente o Adaptive Gateway
# HTTP fixo, autocarregamento de bibliotecas e ambiente pronto para especialistas

import subprocess
import sys
import os

# ==========================
# CONFIGURAÇÕES
# ==========================

GATEWAY_MODULE = "adaptive_gateway.py"  # módulo principal do gateway
DEFAULT_SPECIALTY = "genérico"  # caso não seja informado

# ==========================
# FUNÇÃO DE INICIALIZAÇÃO AUTOMÁTICA
# ==========================

def start_gateway(specialty=DEFAULT_SPECIALTY):
    """
    Inicia o Adaptive Gateway automaticamente com a especialidade informada.
    """
    print(f"[RUM] Ligando núcleo com HTTP fixo e ambiente adaptativo para '{specialty}'...")

    # Verifica se o módulo existe
    if not os.path.exists(GATEWAY_MODULE):
        print(f"[RUM] ERRO: Módulo {GATEWAY_MODULE} não encontrado!")
        return

    # Executa o gateway como subprocesso Python
    subprocess.run([sys.executable, GATEWAY_MODULE], input=specialty.encode())

# ==========================
# EXECUÇÃO PRINCIPAL
# ==========================

if __name__ == "__main__":
    print("=== RUM - Núcleo Ligado ===")
    specialty = input("Digite sua especialidade (ou ENTER para padrão genérico): ")
    if not specialty.strip():
        specialty = DEFAULT_SPECIALTY

    start_gateway(specialty)
