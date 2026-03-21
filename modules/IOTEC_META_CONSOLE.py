# ==========================================================
# IOTEC_META_CONSOLE.py
# Meta-Console Estratégico do Núcleo IOTEC
# ==========================================================

import subprocess
from datetime import datetime

# ==========================================================
# IDENTIDADE DA PLATAFORMA
# ==========================================================

PLATFORM_NAME = "IOTEC PLATFORM"
VERSION = "Meta Console v1.0"

# ==========================================================
# APRESENTAÇÃO
# ==========================================================

def show_banner():

    print("\n" + "═"*65)
    print(f"        {PLATFORM_NAME} — META CONSOLE")
    print("═"*65)

    print("\nPlataforma Inteligente Adaptativa")
    print("SaaS • Enterprise • Hub Tecnológico • IA Aplicada\n")

    print("O núcleo adapta-se à necessidade do contratante.")
    print("Descreva sua demanda e o sistema assumirá a forma ideal.\n")

# ==========================================================
# DIAGNÓSTICO DO CLIENTE
# ==========================================================

def client_diagnosis():

    print("\n📊 DIAGNÓSTICO ESTRATÉGICO\n")

    sector = input("Setor ou área de atuação: ")
    objective = input("Principal objetivo: ")
    problem = input("Problema que deseja resolver: ")

    return {
        "sector": sector,
        "objective": objective,
        "problem": problem,
        "timestamp": datetime.now()
    }

# ==========================================================
# TRADUTOR DE DEMANDA
# ==========================================================

def build_demand(profile):

    demand_text = (
        f"{profile['sector']} "
        f"{profile['objective']} "
        f"{profile['problem']}"
    )

    return demand_text

# ==========================================================
# ATIVAÇÃO DO NÚCLEO
# ==========================================================

def activate_transformation(demand):

    print("\n🧠 Conectando ao Transformation Core...\n")

    try:
        subprocess.run(
            ["python", "TRANSFORMATION_CORE_ENGINE.py"],
            check=True
        )
    except Exception as e:
        print(f"[ERRO] Não foi possível iniciar o núcleo: {e}")

# ==========================================================
# VISÃO COMERCIAL
# ==========================================================

def commercial_view(profile):

    print("\n" + "─"*60)
    print("💼 PROPOSTA INTELIGENTE GERADA")
    print("─"*60)

    print(f"\nSetor identificado: {profile['sector']}")
    print("Modelo recomendado:")

    print("""
✔ Plataforma Adaptativa sob Demanda
✔ Licenciamento Modular ou Total
✔ Inteligência Operacional Integrada
✔ Automação Estratégica
✔ Ambiente Técnico + Comercial Unificado
""")

    print("O núcleo configurará módulos ideais automaticamente.\n")

# ==========================================================
# LOOP PRINCIPAL
# ==========================================================

def main():

    show_banner()

    while True:

        print("\nMENU PRINCIPAL")
        print("[1] Novo diagnóstico")
        print("[2] Sobre a plataforma")
        print("[0] Sair")

        choice = input("\nEscolha: ")

        if choice == "1":

            profile = client_diagnosis()
            demand = build_demand(profile)

            commercial_view(profile)

            activate = input("\nAtivar transformação do núcleo? (s/n): ")

            if activate.lower() == "s":
                activate_transformation(demand)

        elif choice == "2":

            print("""
A IOTEC Platform é um ecossistema tecnológico adaptativo.

O sistema não oferece apenas software.
Ele assume formas operacionais conforme a necessidade
do cliente, setor ou organização.

Licenciamento:
• Modular
• Setorial
• Enterprise completo
""")

        elif choice == "0":
            print("\nEncerrando Meta-Console.")
            break

# ==========================================================

if __name__ == "__main__":
    main()
