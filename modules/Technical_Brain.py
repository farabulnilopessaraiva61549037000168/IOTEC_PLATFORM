import os
from pathlib import Path
from datetime import datetime

class TechnicalBrain:
    def scan_modules(self, base_path="."):
        modules = []
        base = Path(base_path)
        for file in base.glob("*.py"):
            if file.name != os.path.basename(__file__):  # não incluir este arquivo
                modules.append({
                    "name": file.stem,
                    "last_update": datetime.fromtimestamp(file.stat().st_mtime).isoformat()
                })
        return modules
