python - <<EOF
import os
from datetime import datetime

BASE = os.getcwd()

log = f"auto_update_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

with open(log, "w", encoding="utf-8") as f:
    for root, dirs, files in os.walk(BASE):
        for file in files:
            if file.endswith(".py"):
                caminho = os.path.join(root, file)
                f.write(f"OK: {caminho}\n")

print("Varredura do núcleo concluída.")
EOF
