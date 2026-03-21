# auto_library_loader.py
# Código Coringa - Autocarregamento real de bibliotecas conforme especialidade

import subprocess
import sys
import importlib
from datetime import datetime

# ==========================
# MAPA DE BIBLIOTECAS POR ESPECIALIDADE
# ==========================

SPECIALTY_LIBS = {
    "neurocientista": ["numpy", "scipy", "matplotlib"],
    "engenheiro civil": ["numpy", "pandas", "matplotlib"],
    "economista": ["pandas", "numpy", "statsmodels"],
    "jurista": ["docx", "pdfminer.six"],
    "investidor institucional": ["pandas", "yfinance", "matplotlib"],
    "administrador público": ["pandas", "requests", "matplotlib"],
    # pode expandir aqui conforme necessário
}

# ==========================
# FUNÇÃO DE INSTALAÇÃO DINÂMICA
# ==========================

def install_and_import(package):
    try:
        return importlib.import_module(package)
    except ImportError:
        print(f"[{datetime.now()}] Biblioteca {package} não encontrada. Instalando...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"[{datetime.now()}] Biblioteca {package} instalada com sucesso.")
        return importlib.import_module(package)

# ==========================
# FUNÇÃO PRINCIPAL
# ==========================

def load_libraries(specialty):
    specialty = specialty.lower()
    libs = SPECIALTY_LIBS.get(specialty, [])
    
    loaded_libs = {}
    for lib in libs:
        loaded_libs[lib] = install_and_import(lib)
    
    print(f"[{datetime.now()}] Todas as bibliotecas para {specialty.title()} carregadas.")
    return loaded_libs

# ==========================
# TESTE INTERATIVO
# ==========================

if __name__ == "__main__":
    print("=== Autocarregamento de Bibliotecas do Núcleo ===")
    specialty = input("Digite sua especialidade: ")
    loaded = load_libraries(specialty)
    print(f"Bibliotecas carregadas: {list(loaded.keys())}")
