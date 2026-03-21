import os
import json
import pyttsx3
import time
from datetime import datetime
from threading import Thread

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
MODULES_PATH = os.path.join(BASE_PATH, "modules")
MODULES_EXTRA_PATH = os.path.join(BASE_PATH, "modules_extra")
LOG_PATH = os.path.join(BASE_PATH, "logs")
LOG_FILE = os.path.join(LOG_PATH, "voice_supervisor.log")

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

# Função segura para carregar JSON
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

# Função que verifica módulos e ativa voz
def verificar_modulos():
    scripts_verificados = set()
    while True:
        scripts = []
        for root, dirs, files in os.walk(BASE_PATH):
            for file in files:
                if file.endswith(".py") and file != os.path.basename(__file__):
                    scripts.append(os.path.join(root, file))

        for script_path in scripts:
            if script_path in scripts_verificados:
                continue  # já processado

            file_name = os.path.basename(script_path)
            meta_path = os.path.join(os.path.dirname(script_path), file_name.replace(".py", ".json"))
            meta = carregar_json(meta_path)

            # Move para modules_extra se necessário
            if os.path.dirname(script_path) not in [MODULES_PATH, MODULES_EXTRA_PATH]:
                dest_path = MODULES_EXTRA_PATH
                novo_path = os.path.join(dest_path, file_name)
                os.rename(script_path, novo_path)
                log(f"Reposicionado {file_name} para {dest_path}")
                script_path = novo_path

            # Ativa voz
            if meta.get("voz_ativa") or meta.get("narrador_eventos"):
                log(f"Ativando voz para módulo: {file_name}")
                falar(f"Módulo {file_name} pronto para comunicação.")

            scripts_verificados.add(script_path)

        time.sleep(5)  # pausa de 5 segundos antes da próxima verificação

# Executa verificação contínua em thread separada
if __name__ == "__main__":
    log("=== Supervisor de voz contínuo iniciado ===")
    verificar_modulos()
