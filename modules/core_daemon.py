# core_daemon.py
# Guardião permanente do Núcleo

import subprocess
import time
import os
from datetime import datetime

RUN_FILE = "run.py"
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "daemon.log")

CHECK_INTERVAL = 10  # segundos


def log(msg):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}] {msg}\n")
    print(msg)


def iniciar_nucleo():
    log("Iniciando núcleo...")
    processo = subprocess.Popen(["python", RUN_FILE])
    return processo


def daemon():
    log("DAEMON DO NÚCLEO ATIVO")

    processo = iniciar_nucleo()

    while True:
        time.sleep(CHECK_INTERVAL)

        # verifica se morreu
        if processo.poll() is not None:
            log("Núcleo parado. Reiniciando automaticamente...")
            processo = iniciar_nucleo()
        else:
            log("Núcleo funcionando normalmente.")


if __name__ == "__main__":
    daemon()
