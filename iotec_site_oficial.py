# ============================================================
# IOTEC_SITE_OFICIAL.py
# Site oficial da IOTEC - Construtora de Tecnologia
# Portal público institucional e comercial
# ============================================================

from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, request, redirect, url_for, render_template_string, flash, jsonify

# ============================================================
# CONFIG
# ============================================================

APP_NAME = "IOTEC — Construtora de Tecnologia"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "iotec_site_oficial.db"

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5003"))
SECRET_KEY = os.environ.get("IOTEC_SECRET_KEY", "iotec-site-secret-key")

WHATSAPP_LINK = "https://wa.me/5588999999999"
EMAIL_COMERCIAL = "contato@iotec.local"

app = Flask(__name__)
app.secret_key = SECRET_KEY

# ============================================================
# CATÁLOGO
# ============================================================

SOLUTIONS = [
    {
        "slug": "educacao",
        "title": "Plataforma de Gestão para Secretaria de Educação",
        "price_setup": 3500.00,
        "price_monthly": 497.00,
        "summary": "Solução para acompanhamento educacional, indicadores, relatórios e visão executiva da secretaria.",
        "audience": "Secretarias Municipais de Educação",
        "features": [
            "Painel executivo",
            "Indicadores educacionais",
            "Relatórios gerenciais",
            "Acompanhamento institucional",
        ],
    },
    {
        "slug": "saude",
        "title": "Plataforma de Gestão para Secretaria de Saúde",
        "price_setup": 4500.00,
        "price_monthly": 697.00,
        "summary": "Solução para monitoramento institucional, indicadores da saúde e apoio à gestão pública.",
        "audience": "Secretarias Municipais de Saúde",
        "features": [
            "Painel executivo",
            "Indicadores da saúde",
            "Relatórios estratégicos",
            "Visão gerencial integrada",
        ],
    },
    {
        "slug": "gabinete",
        "title": "Painel de Gabinete e Gestão Estratégica",
        "price_setup": 2500.00,
        "price_monthly": 397.00,
        "summary": "Solução para gabinete, acompanhamento de demandas, metas e organização institucional.",
        "audience": "Gabinetes, mandatos e equipes estratégicas",
        "features": [
            "Painel de demandas",
            "Acompanhamento de metas",
            "Relatórios executivos",
            "Base de gestão estratégica",
        ],
    },
]

# ============================================================
# DB
# ============================================================

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        whatsapp TEXT,
        organization TEXT,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS custom_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        whatsapp TEXT,
        organization TEXT,
        sector TEXT,
        problem_description TEXT NOT NULL,
        desired_modules TEXT,
        budget_range TEXT,
        created_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'novo'
    )
    """)

    conn.commit()
    conn.close()

# ============================================================
# HELPERS
# ============================================================

def now_str() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def find_solution(slug: str):
    for item in SOLUTIONS:
        if item["slug"] == slug:
            return item
    return None


BASE_HTML = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>{{ title }}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background: #f4f7fb;
      color: #0f172a;
    }
    .nav {
      position: sticky;
      top: 0;
      z-index: 1000;
      background: #0b1220;
      color: #fff;
      border-bottom: 1px solid rgba(255,255,255,0.08);
    }
    .nav-inner {
      max-width: 1180px;
      margin: 0 auto;
      padding: 14px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 18px;
      flex-wrap: wrap;
    }
    .brand {
      font-size: 20px;
      font-weight: bold;
      letter-spacing: 0.3px;
    }
    .brand span {
      color: #38bdf8;
    }
    .nav-links a {
      color: #fff;
      text-decoration: none;
      margin-left: 14px;
      font-weight: bold;
      font-size: 14px;
    }
    .hero {
      background: linear-gradient(135deg, #0b1220 0%, #0f172a 60%, #1e293b 100%);
      color: #fff;
      padding: 70px 20px 60px 20px;
    }
    .hero-inner {
      max-width: 1180px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 24px;
      align-items: center;
    }
    .hero h1 {
      margin: 0 0 14px 0;
      font-size: 42px;
      line-height: 1.1;
    }
    .hero p {
      color: #cbd5e1;
      font-size: 18px;
      line-height: 1.6;
      margin-bottom: 22px;
    }
    .hero-card {
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 18px;
      padding: 24px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.22);
    }
    .hero-card h3 {
      margin-top: 0;
      font-size: 20px;
    }
    .hero-card ul {
      padding-left: 18px;
      color: #e2e8f0;
      line-height: 1.8;
    }
    .container {
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 20px;
    }
    .section-title {
      font-size: 30px;
      margin: 8px 0 8px 0;
    }
    .section-sub {
      color: #475569;
      line-height: 1.7;
      margin-bottom: 20px;
    }
    .panel, .card {
      background: #fff;
      border-radius: 16px;
      padding: 22px;
      box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08);
      margin-bottom: 20px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
      gap: 18px;
    }
    .two {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }
    @media (max-width: 900px) {
      .hero-inner, .two { grid-template-columns: 1fr; }
      .hero h1 { font-size: 34px; }
    }
    .badge {
      display: inline-block;
      padding: 6px 10px;
      border-radius: 999px;
      background: #e2e8f0;
      font-size: 12px;
      margin-bottom: 10px;
      color: #0f172a;
      font-weight: bold;
    }
    .price {
      font-size: 24px;
      font-weight: bold;
      color: #16a34a;
      margin: 8px 0;
    }
    .muted {
      color: #475569;
    }
    .btn {
      display: inline-block;
      padding: 12px 16px;
      border-radius: 10px;
      background: #0f172a;
      color: white;
      text-decoration: none;
      font-weight: bold;
      border: none;
      cursor: pointer;
      margin-right: 10px;
      margin-top: 8px;
    }
    .btn.secondary {
      background: #334155;
    }
    .btn.light {
      background: #e2e8f0;
      color: #0f172a;
    }
    label {
      display: block;
      font-weight: bold;
      margin-top: 14px;
      margin-bottom: 6px;
    }
    input, textarea, select {
      width: 100%;
      padding: 12px;
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      font-size: 14px;
      background: #fff;
    }
    textarea {
      min-height: 130px;
      resize: vertical;
    }
    .flash {
      background: #ecfccb;
      color: #365314;
      border: 1px solid #bef264;
      border-radius: 10px;
      padding: 12px;
      margin-bottom: 16px;
    }
    .contract-box {
      border: 1px solid #e2e8f0;
      border-radius: 14px;
      padding: 16px;
      background: #f8fafc;
      line-height: 1.8;
    }
    .footer {
      background: #0b1220;
      color: #cbd5e1;
      margin-top: 30px;
    }
    .footer-inner {
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 20px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }
    .footer a {
      color: #38bdf8;
      text-decoration: none;
    }
    .small {
      font-size: 13px;
      color: #64748b;
    }
  </style>
</head>
<body>
  <div class="nav">
    <div class="nav-inner">
      <div class="brand">IOTEC <span>Construtora de Tecnologia</span></div>
      <div class="nav-links">
        <a href="{{ url_for('home') }}">Início</a>
        <a href="{{ url_for('solutions_page') }}">Soluções</a>
        <a href="{{ url_for('sob_medida') }}">Sob medida</a>
        <a href="{{ url_for('contratos') }}">Contratação</a>
        <a href="{{ url_for('contato') }}">Contato</a>
      </div>
    </div>
  </div>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      <div class="container">
        {% for m in messages %}
          <div class="flash">{{ m }}</div>
        {% endfor %}
      </div>
    {% endif %}
  {% endwith %}

  {{ body|safe }}

  <div class="footer">
    <div class="footer-inner">
      <div>
        <h3>IOTEC — Construtora de Tecnologia</h3>
        <p>Soluções digitais para gestão pública, gabinetes, instituições e projetos sob demanda.</p>
        <p class="small">Atualizado em {{ now }}</p>
      </div>
      <div>
        <h3>Contato</h3>
        <p>E-mail: <a href="mailto:{{ email_comercial }}">{{ email_comercial }}</a></p>
        <p>WhatsApp: <a href="{{ whatsapp_link }}" target="_blank">Abrir conversa</a></p>
      </div>
    </div>
  </div>
</body>
</html>
"""


def render_page(title: str, body: str):
    return render_template_string(
        BASE_HTML,
        title=title,
        body=body,
        now=now_str(),
        email_comercial=EMAIL_COMERCIAL,
        whatsapp_link=WHATSAPP_LINK,
    )

# ============================================================
# ROTAS
# ============================================================

@app.route("/")
def home():
    cards = ""
    for item in SOLUTIONS:
        cards += f"""
        <div class="card">
          <div class="badge">{item['audience']}</div>
          <h3>{item['title']}</h3>
          <p class="muted">{item['summary']}</p>
          <div class="price">Implantação: {brl(item['price_setup'])}</div>
          <p><strong>Mensalidade:</strong> {brl(item['price_monthly'])}</p>
          <a class="btn" href="{url_for('solution_detail', slug=item['slug'])}">Ver solução</a>
          <a class="btn secondary" href="{url_for('contato')}">Solicitar demonstração</a>
        </div>
        """

    body = f"""
    <div class="hero">
      <div class="hero-inner">
        <div>
          <h1>Plataformas inteligentes para gestão pública e institucional</h1>
          <p>
            A IOTEC desenvolve soluções digitais prontas e sob medida para secretarias,
            gabinetes, equipes estratégicas e instituições que precisam organizar, monitorar,
            analisar e decidir melhor.
          </p>
          <a class="btn" href="{url_for('solutions_page')}">Ver soluções prontas</a>
          <a class="btn secondary" href="{url_for('sob_medida')}">Solicitar sistema sob medida</a>
        </div>
        <div class="hero-card">
          <h3>Modelo IOTEC</h3>
          <ul>
            <li>Soluções prontas por módulo</li>
            <li>Implantação inicial estruturada</li>
            <li>Mensalidade de suporte e evolução</li>
            <li>Projetos sob medida para necessidades específicas</li>
            <li>Foco em gestão pública e institucional</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="container">
      <div class="panel">
        <h2 class="section-title">Soluções em destaque</h2>
        <p class="section-sub">
          Você pode contratar uma solução pronta ou solicitar uma plataforma desenhada para a sua realidade.
        </p>
        <div class="grid">
          {cards}
        </div>
      </div>

      <div class="two">
        <div class="panel">
          <h2>Produtos prontos</h2>
          <p class="muted">
            Módulos com implantação mais rápida, apresentação objetiva e estrutura comercial definida.
          </p>
          <a class="btn" href="{url_for('solutions_page')}">Explorar catálogo</a>
        </div>
        <div class="panel">
          <h2>Sistemas sob medida</h2>
          <p class="muted">
            Você informa o problema, o setor e a necessidade. A IOTEC estrutura a solução ideal.
          </p>
          <a class="btn secondary" href="{url_for('sob_medida')}">Solicitar projeto</a>
        </div>
      </div>
    </div>
    """
    return render_page(f"Início | {APP_NAME}", body)


@app.route("/solucoes")
def solutions_page():
    cards = ""
    for item in SOLUTIONS:
        features = "".join(f"<li>{f}</li>" for f in item["features"])
        cards += f"""
        <div class="card">
          <div class="badge">{item['audience']}</div>
          <h3>{item['title']}</h3>
          <p class="muted">{item['summary']}</p>
          <div class="price">{brl(item['price_setup'])}</div>
          <p><strong>Mensalidade:</strong> {brl(item['price_monthly'])}</p>
          <ul>{features}</ul>
          <a class="btn" href="{url_for('solution_detail', slug=item['slug'])}">Detalhes</a>
          <a class="btn secondary" href="{url_for('contato')}">Quero apresentar ao gestor</a>
        </div>
        """

    body = f"""
    <div class="container">
      <div class="panel">
        <h1 class="section-title">Soluções prontas</h1>
        <p class="section-sub">
          Catálogo inicial da IOTEC com implantação por módulo e mensalidade de continuidade.
        </p>
        <div class="grid">
          {cards}
        </div>
      </div>
    </div>
    """
    return render_page(f"Soluções | {APP_NAME}", body)


@app.route("/solucoes/<slug>")
def solution_detail(slug: str):
    item = find_solution(slug)
    if not item:
        return "Solução não encontrada.", 404

    features = "".join(f"<li>{f}</li>" for f in item["features"])

    body = f"""
    <div class="container">
      <div class="panel">
        <div class="badge">{item['audience']}</div>
        <h1 class="section-title">{item['title']}</h1>
        <p class="section-sub">{item['summary']}</p>

        <div class="two">
          <div class="card">
            <h3>Composição comercial</h3>
            <p><strong>Implantação:</strong> {brl(item['price_setup'])}</p>
            <p><strong>Mensalidade:</strong> {brl(item['price_monthly'])}</p>
            <p class="muted">
              A implantação cobre configuração inicial, estruturação e ativação da solução.
            </p>
          </div>
          <div class="card">
            <h3>Recursos principais</h3>
            <ul>{features}</ul>
          </div>
        </div>

        <p>
          <a class="btn" href="{url_for('contato')}">Solicitar demonstração</a>
          <a class="btn secondary" href="{url_for('sob_medida')}">Preciso de versão personalizada</a>
        </p>
      </div>
    </div>
    """
    return render_page(f"{item['title']} | {APP_NAME}", body)


@app.route("/sob-medida", methods=["GET", "POST"])
def sob_medida():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        whatsapp = request.form.get("whatsapp", "").strip()
        organization = request.form.get("organization", "").strip()
        sector = request.form.get("sector", "").strip()
        problem_description = request.form.get("problem_description", "").strip()
        desired_modules = request.form.get("desired_modules", "").strip()
        budget_range = request.form.get("budget_range", "").strip()

        if not name or not email or not problem_description:
            flash("Preencha nome, e-mail e descrição da necessidade.")
            return redirect(url_for("sob_medida"))

        conn = get_conn()
        conn.execute("""
            INSERT INTO custom_requests (
                name, email, whatsapp, organization, sector,
                problem_description, desired_modules, budget_range,
                created_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, email, whatsapp, organization, sector,
            problem_description, desired_modules, budget_range,
            now_str(), "novo"
        ))
        conn.commit()
        conn.close()

        flash("Solicitação enviada com sucesso.")
        return redirect(url_for("sob_medida"))

    body = """
    <div class="container">
      <div class="panel">
        <h1 class="section-title">Solicitar sistema sob medida</h1>
        <p class="section-sub">
          A IOTEC também atua como construtora de tecnologia: você informa o problema,
          a necessidade e o contexto, e nós estruturamos a plataforma.
        </p>

        <form method="post">
          <label>Nome</label>
          <input name="name" required>

          <label>E-mail</label>
          <input name="email" type="email" required>

          <label>WhatsApp</label>
          <input name="whatsapp">

          <label>Órgão / empresa</label>
          <input name="organization">

          <label>Setor</label>
          <select name="sector">
            <option value="">Selecione</option>
            <option>Educação</option>
            <option>Saúde</option>
            <option>Gabinete</option>
            <option>Administração</option>
            <option>Jurídico</option>
            <option>Privado</option>
            <option>Outro</option>
          </select>

          <label>Descreva a necessidade</label>
          <textarea name="problem_description" required></textarea>

          <label>Módulos desejados</label>
          <textarea name="desired_modules"></textarea>

          <label>Faixa de orçamento</label>
          <select name="budget_range">
            <option value="">Selecione</option>
            <option>Até R$ 3.000</option>
            <option>R$ 3.000 a R$ 8.000</option>
            <option>R$ 8.000 a R$ 15.000</option>
            <option>Acima de R$ 15.000</option>
          </select>

          <p style="margin-top:16px;">
            <button class="btn" type="submit">Enviar solicitação</button>
          </p>
        </form>
      </div>
    </div>
    """
    return render_page(f"Sob medida | {APP_NAME}", body)


@app.route("/contratos")
def contratos():
    body = """
    <div class="container">
      <div class="panel">
        <h1 class="section-title">Contratação e formalização</h1>
        <p class="section-sub">
          A IOTEC trabalha com implantação inicial, continuidade mensal e projetos sob medida,
          com formalização compatível com a natureza da contratação.
        </p>

        <div class="two">
          <div class="contract-box">
            <h3>Modelo por módulo</h3>
            <p>Implantação inicial da solução</p>
            <p>Mensalidade de suporte, manutenção e evolução</p>
            <p>Apresentação institucional e demonstração prévia</p>
          </div>
          <div class="contract-box">
            <h3>Modelo sob medida</h3>
            <p>Levantamento da necessidade</p>
            <p>Proposta técnica e comercial</p>
            <p>Desenvolvimento e implantação conforme escopo</p>
          </div>
        </div>

        <div class="panel">
          <h2>Observação comercial</h2>
          <p class="muted">
            A contratação pode ocorrer por módulo, pacote institucional ou projeto personalizado,
            conforme a necessidade do órgão ou da instituição.
          </p>
        </div>
      </div>
    </div>
    """
    return render_page(f"Contratação | {APP_NAME}", body)


@app.route("/contato", methods=["GET", "POST"])
def contato():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        whatsapp = request.form.get("whatsapp", "").strip()
        organization = request.form.get("organization", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Preencha nome, e-mail e mensagem.")
            return redirect(url_for("contato"))

        conn = get_conn()
        conn.execute("""
            INSERT INTO leads (name, email, whatsapp, organization, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, whatsapp, organization, message, now_str()))
        conn.commit()
        conn.close()

        flash("Contato enviado com sucesso.")
        return redirect(url_for("contato"))

    body = f"""
    <div class="container">
      <div class="panel">
        <h1 class="section-title">Contato comercial</h1>
        <p class="section-sub">
          Solicite apresentação, demonstração, proposta ou esclarecimentos sobre a IOTEC.
        </p>

        <div class="two">
          <div class="card">
            <h3>Fale conosco</h3>
            <p><strong>E-mail:</strong> {EMAIL_COMERCIAL}</p>
            <p><strong>WhatsApp:</strong> <a href="{WHATSAPP_LINK}" target="_blank">Abrir conversa</a></p>
          </div>
          <div class="card">
            <h3>Mensagem rápida</h3>
            <p class="muted">Preencha o formulário ao lado ou fale diretamente pelo WhatsApp.</p>
          </div>
        </div>

        <form method="post">
          <label>Nome</label>
          <input name="name" required>

          <label>E-mail</label>
          <input name="email" type="email" required>

          <label>WhatsApp</label>
          <input name="whatsapp">

          <label>Órgão / empresa</label>
          <input name="organization">

          <label>Mensagem</label>
          <textarea name="message" required></textarea>

          <p style="margin-top:16px;">
            <button class="btn" type="submit">Enviar contato</button>
          </p>
        </form>
      </div>
    </div>
    """
    return render_page(f"Contato | {APP_NAME}", body)


@app.route("/api/health")
def api_health():
    return jsonify({
        "ok": True,
        "app": APP_NAME,
        "time": now_str(),
        "solutions_count": len(SOLUTIONS),
        "db_exists": DB_PATH.exists(),
    })

# ============================================================
# MAIN
# ============================================================

def main():
    init_db()
    print("=" * 70)
    print(APP_NAME)
    print("=" * 70)
    print(f"Banco: {DB_PATH}")
    print(f"Site : http://{HOST}:{PORT}")
    print("=" * 70)
    app.run(host=HOST, port=PORT, debug=True)


if __name__ == "__main__":
    main()