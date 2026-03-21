import os
import sys

print("=" * 50)
print("      IOTEC PLATFORM - BOOTSTRAP OFICIAL")
print("=" * 50)

# Definir diretório raiz
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
sys.path.append(os.path.join(BASE_DIR, "modules"))
sys.path.append(os.path.join(BASE_DIR, "modules_extra"))

print(f"Diretório raiz definido: {BASE_DIR}")

# Testar carregamento de módulos principais
try:
    import modules.nucleo as nucleo
    print("✔ Núcleo carregado com sucesso")
except Exception as e:
    print("⚠ Erro ao carregar núcleo:", e)

print("\nSistema inicializado com sucesso.")
print("=" * 50)

input("Pressione ENTER para sair...")