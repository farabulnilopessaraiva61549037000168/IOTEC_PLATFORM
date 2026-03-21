import os
import shutil
from pathlib import Path
from datetime import datetime


# ==================================================
# CONFIGURAÇÃO CENTRAL
# ==================================================

BASE_DIR = Path.cwd()
MODULES_DIR = BASE_DIR / "modules"
CORE_DIR = BASE_DIR / "core"
LOG_DIR = BASE_DIR / "logs"
MARKET_DIR = BASE_DIR / "marketplace"


# ==================================================
# LOGGER DO NÚCLEO
# ==================================================

class CoreLogger:

    def __init__(self):
        LOG_DIR.mkdir(exist_ok=True)
        self.logfile = LOG_DIR / f"log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    def write(self, message):
        print(message)
        with open(self.logfile, "a", encoding="utf-8") as f:
            f.write(message + "\n")


logger = CoreLogger()


# ==================================================
# PREPARAÇÃO DO AMBIENTE
# ==================================================

def prepare_environment():
    logger.write("\n[CORE] Preparando ambiente...")

    for folder in [MODULES_DIR, CORE_DIR, LOG_DIR, MARKET_DIR]:
        folder.mkdir(exist_ok=True)

    logger.write("[OK] Estrutura do núcleo validada.")


# ==================================================
# VARREDURA DO NÚCLEO
# ==================================================

def scan_modules():
    logger.write("\n🔎 Escaneando módulos...")

    modules = []

    for root, _, files in os.walk(BASE_DIR):
        for file in files:
            if file.endswith(".py") and file != Path(__file__).name:
                modules.append(Path(root) / file)

    logger.write(f"[OK] {len(modules)} módulos encontrados.")
    return modules


# ==================================================
# ORGANIZAÇÃO AUTOMÁTICA
# ==================================================

def organize_modules(modules):
    logger.write("\n📦 Organizando módulos...")

    for module in modules:
        if MODULES_DIR not in module.parents:
            destino = MODULES_DIR / module.name

            try:
                shutil.move(str(module), destino)
                logger.write(f"[MOVIDO] {module.name}")
            except Exception as e:
                logger.write(f"[ERRO] {module.name}: {e}")

    logger.write("[OK] Organização concluída.")


# ==================================================
# AUDITORIA DO SISTEMA
# ==================================================

def audit_core():
    logger.write("\n🧠 Auditoria do núcleo iniciada...")

    total = 0

    for file in MODULES_DIR.glob("*.py"):
        total += 1

    logger.write(f"[AUDIT] Total de módulos ativos: {total}")
    logger.write("[OK] Auditoria finalizada.")


# ==================================================
# MENU DO CONSOLE
# ==================================================

def console():
    while True:
        print("""
==============================
🌌 CONSOLE MESTRE DO NÚCLEO
==============================

1 - Preparar ambiente
2 - Escanear núcleo
3 - Organizar módulos
4 - Auditoria completa
5 - Execução total automática
0 - Sair
""")

        choice = input("Comando: ")

        if choice == "1":
            prepare_environment()

        elif choice == "2":
            scan_modules()

        elif choice == "3":
            mods = scan_modules()
            organize_modules(mods)

        elif choice == "4":
            audit_core()

        elif choice == "5":
            prepare_environment()
            mods = scan_modules()
            organize_modules(mods)
            audit_core()

        elif choice == "0":
            logger.write("\n[CORE] Encerrando console.")
            break

        else:
            print("Comando inválido.")


# ==================================================
# START
# ==================================================

if __name__ == "__main__":
    logger.write("[LOG] Console Mestre iniciado.")
    console()
