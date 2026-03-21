import os
import json
import pyttsx3
from datetime import datetime

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
MODULES_PATH = os.path.join(BASE_PATH, "modules")
MODULES_EXTRA_PATH = os.path.join(BASE_PATH, "modules_extra")
LOG_PATH = os.path.join(BASE_PATH, "logs")
LOG_FILE = os.path.join(LOG_PATH, "voice_supervisor.log")

# Garante que pastas existam
for path in [MODULES_PATH, MODULES_EXTRA_PATH, LOG_PATH]:
    if not os.path.exists(path):
        os.makedirs(path)

# Função de log
def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {msg}\n")
    print(msg)

# Função de voz
def falar(texto):
    engine = pyttsx3.init()
    engine.say(texto)
    engine.runAndWait()

# Função para ler JSON de forma segura
def carregar_json(meta_path):
    try:
        with open(meta_path, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        log(f"Arquivo JSON corrompido ou inexistente, criando novo: {os.path.basename(meta_path)}")
        meta = {"voz_ativa": False, "narrador_eventos": False}
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=4)
        return meta

# Função principal
def verificar_modulos():
    log("=== Iniciando verificação de módulos com necessidade de voz ===")
    scripts = []

    # Varre todas as pastas do núcleo
    for root, dirs, files in os.walk(BASE_PATH):
        for file in files:
            if file.endswith(".py") and file != "module_voice_supervisor.py":
                scripts.append(os.path.join(root, file))

    for script_path in scripts:
        file_name = os.path.basename(script_path)
        meta_path = os.path.join(os.path.dirname(script_path), file_name.replace(".py", ".json"))
        meta = carregar_json(meta_path)

        # Move módulo para modules_extra se estiver fora
        if os.path.dirname(script_path) not in [MODULES_PATH, MODULES_EXTRA_PATH]:
            dest_path = MODULES_EXTRA_PATH
            novo_path = os.path.join(dest_path, file_name)
            os.rename(script_path, novo_path)
            log(f"Reposicionado {file_name} para {dest_path}")
            script_path = novo_path

        # Ativa voz se necessário
        if meta.get("voz_ativa") or meta.get("narrador_eventos"):
            log(f"Ativando voz para módulo: {file_name}")
            falar(f"Módulo {file_name} pronto para comunicação.")

    log("=== Verificação de módulos concluída ===")

if __name__ == "__main__":
    verificar_modulos()
