import os
import json
from datetime import datetime

BASE = os.getcwd()

print("\n=== AUDITORIA FORENSE PROFUNDA ===\n")

arquivos_py = 0
linhas_codigo = 0

for raiz, _, files in os.walk(BASE):
    for f in files:
        if f.endswith(".py"):
            arquivos_py += 1
            try:
                with open(os.path.join(raiz,f),encoding="utf-8") as arq:
                    linhas_codigo += len(arq.readlines())
            except:
                pass

anos_homem = round(linhas_codigo / 12000,2)

indice_resiliencia = min(100, (arquivos_py * 3))

capacidade_receita_dia = arquivos_py * 150

relatorio = {
    "data": datetime.now().isoformat(),
    "engenharia": {
        "arquivos_python": arquivos_py,
        "linhas_codigo": linhas_codigo,
        "anos_homem_equivalente": anos_homem
    },
    "risco_operacional": {
        "indice_resiliencia_percentual": indice_resiliencia,
        "nivel": "ALTO" if indice_resiliencia > 60 else "MODERADO"
    },
    "capacidade_arrecadacao_teorica": {
        "receita_diaria_estimada_BRL": capacidade_receita_dia,
        "modelo": "projecao ecossistema digital"
    }
}

os.makedirs("LOGS", exist_ok=True)

saida = "LOGS/RELATORIO_FORENSE_IOTEC.json"

with open(saida,"w",encoding="utf-8") as f:
    json.dump(relatorio,f,indent=4,ensure_ascii=False)

print("Auditoria forense concluída.")
print("Relatório:",saida)
print("Anos-homem equivalentes:",anos_homem)
