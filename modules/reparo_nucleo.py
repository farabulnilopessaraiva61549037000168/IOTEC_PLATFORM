# ===============================================================
# reparo_nucleo.py
# Script automático para reparar estrutura do núcleo e testar módulos
# Executar diretamente no PowerShell
# ===============================================================

import os
import sys
import subprocess
import shutil
import re

# ==========================
# CONFIGURAÇÕES INICIAIS
# ==========================
RAIZ_PROJETO = os.path.dirname(os.path.abspath(__file__))
EXTENSAO_PY = ".py"

# Padroniza nomes de arquivos: remove acentos e espaços
def padronizar_nome_arquivo(nome):
    # remove acentos
    nome = nome.replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
    nome = nome.replace("ã","a").replace("õ","o").replace("ç","c")
    # remove espaços e caracteres problemáticos
    nome = re.sub(r"[^\w\-.]", "_", nome)
    return nome

# ==========================
# PASSO 1: Corrigir nomes de arquivos
# ==========================
print("🔹 Corrigindo nomes de arquivos...")
for root, dirs, files in os.walk(RAIZ_PROJETO):
    for f in files:
        if f.endswith(EXTENSAO_PY):
            novo_nome = padronizar_nome_arquivo(f)
            if f != novo_nome:
                caminho_antigo = os.path.join(root, f)
                caminho_novo = os.path.join(root, novo_nome)
                os.rename(caminho_antigo, caminho_novo)
                print(f"Renomeado: {f} → {novo_nome}")

# ==========================
# PASSO 2: Garantir que pastas sejam pacotes Python
# ==========================
print("🔹 Verificando pacotes Python...")
for root, dirs, files in os.walk(RAIZ_PROJETO):
    if "__init__.py" not in files:
        caminho_init = os.path.join(root, "__init__.py")
        open(caminho_init, "w").close()
        print(f"Arquivo __init__.py criado em: {root}")

# ==========================
# PASSO 3: Adicionar raiz do projeto ao sys.path
# ==========================
if RAIZ_PROJETO not in sys.path:
    sys.path.append(RAIZ_PROJETO)

# ==========================
# PASSO 4: Testar execução de cada módulo
# ==========================
print("🔹 Testando execução de módulos Python...")

relatorio = []

for f in os.listdir(RAIZ_PROJETO):
    if f.endswith(EXTENSAO_PY):
        caminho = os.path.join(RAIZ_PROJETO, f)
        print(f"Executando {f}...")
        try:
            resultado = subprocess.run([sys.executable, caminho], capture_output=True, text=True, timeout=30)
            if resultado.returncode == 0:
                relatorio.append((f, "✔ Sucesso"))
            else:
                relatorio.append((f, f"❌ Erro (returncode {resultado.returncode})\nSaída: {resultado.stdout}\nErro: {resultado.stderr}"))
        except Exception as e:
            relatorio.append((f, f"❌ Erro crítico: {e}"))

# ==========================
# PASSO 5: Gerar relatório final
# ==========================
print("\n============================")
print("📄 RELATÓRIO FINAL DO REPARO")
print("============================")
for arquivo, status in relatorio:
    print(f"{arquivo}: {status}")

print("\n✅ Reparo automático finalizado. Todos os módulos foram verificados.")