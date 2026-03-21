# ============================================================
# IOTEC DEMO BANCÁRIO - EXECUTÁVEL LOCAL
# Gera interface profissional e abre no navegador
# ============================================================

import os
import webbrowser
from pathlib import Path

# -------------------------------
# LOCAL DA ÁREA DE TRABALHO
# -------------------------------
def get_desktop():
    paths = [
        Path.home() / "Desktop",
        Path.home() / "Área de Trabalho"
    ]
    for p in paths:
        if p.exists():
            return p
    return Path.home()

# -------------------------------
# HTML DA DEMONSTRAÇÃO
# -------------------------------
HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Painel Gerencial Bancário</title>
<style>
body {
    margin: 0;
    font-family: Arial;
    background: #0f172a;
    color: white;
}
.header {
    background: #1e293b;
    padding: 20px;
    font-size: 20px;
}
.container {
    padding: 20px;
}
.card {
    background: #1e293b;
    padding: 20px;
    margin-bottom: 15px;
    border-radius: 10px;
}
h1 {
    margin: 0 0 10px 0;
}
.indicator {
    font-size: 28px;
    color: #38bdf8;
}
</style>
</head>

<body>

<div class="header">
Painel Gerencial – Ambiente Demonstrativo
</div>

<div class="container">

<h1>Bem-vindo, Jarderson</h1>
<p>Este ambiente demonstra como um sistema pode apoiar decisões operacionais no dia a dia da agência.</p>

<div class="card">
<h3>Situação Atual</h3>
<p>Hoje o volume de atendimento indica possível sobrecarga operacional.</p>
</div>

<div class="card">
<h3>Indicadores</h3>
<div class="indicator">Tempo médio: 18 min</div>
<div class="indicator">Fila: Alta</div>
</div>

<div class="card">
<h3>Sugestão do Sistema</h3>
<p>Redistribuir atendimentos e priorizar operações rápidas.</p>
</div>

<div class="card">
<h3>Proposta</h3>
<p>Sistema adaptável para gestão operacional com análise inteligente e relatórios automatizados.</p>
</div>

</div>

</body>
</html>
"""

# -------------------------------
# SALVAR E ABRIR
# -------------------------------
def main():
    desktop = get_desktop()
    file_path = desktop / "IOTEC_DEMO_BANCARIO.html"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(HTML)

    webbrowser.open(str(file_path))

    print("Arquivo criado em:", file_path)

if __name__ == "__main__":
    main()