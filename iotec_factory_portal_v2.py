# ============================================================
# IOTEC_FACTORY_PORTAL_V2.py
# Portal comercial IOTEC
# - Soluções prontas
# - Solicitar sistema sob medida
# - Cadastro e login
# - Contratação
# - Pagamento com QR Code por produto
# - Liberação manual
# - Painel do cliente
# ============================================================

from __future__ import annotations

import os
import sqlite3
import secrets
from datetime import datetime
from pathlib import Path
from typing import Optional

from flask import (
    Flask,
    request,
    redirect,
    url_for,
    render_template_string,
    jsonify,
    session,
    flash,
)

# ============================================================
# CONFIGURAÇÃO
# ============================================================

APP_NAME = "IOTEC Factory Portal V2"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "iotec_factory.db"

SECRET_KEY = os.environ.get("IOTEC_SECRET_KEY", "iotec-secret-dev-key-change-this")
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5002"))

# ============================================================
# PAGAMENTO PIX
# ============================================================

PIX_TITULAR = "IOTEC TECNOLOGIA"
PIX_CHAVE = "a4b216a6-852e-4937-b796-fe7c27730595"
PIX_BANCO = "PicPay Empresas"

QR_CODES = {
    "educacao": "/static/qrcode_educacao.png",
    "saude": "/static/qrcode_saude.png",
    "gabinete": "/static/qrcode_gabinete.png",
}

# ============================================================
# CATÁLOGO
# ============================================================

SOLUTIONS = [
    {
        "slug": "educacao",
        "title": "Plataforma de Gestão para Secretaria de Educação",
        "price_setup": 3500.00,
        "price_monthly": 497.00,
        "summary": "Painel institucional com indicadores, relatórios, cadastros e visão gerencial.",
        "audience": "Secretarias Municipais de Educação",
        "features": [
            "Painel executivo",
            "Indicadores escolares",
            "Relatórios gerenciais",
            "Módulo de acompanhamento",
        ],
    },
    {
        "slug": "saude",
        "title": "Plataforma de Gestão para Secretaria de Saúde",
        "price_setup": 4500.00,
        "price_monthly": 697.00,
        "summary": "Visão consolidada de indicadores, unidades, fluxos e monitoramento institucional.",
        "audience": "Secretarias Municipais de Saúde",
        "features": [
            "Painel executivo",
            "Indicadores de saúde",
            "Mapas e relatórios",
            "Monitoramento operacional",
        ],
    },
    {
        "slug": "gabinete",
        "title": "Painel de Gabinete e Gestão Estratégica",
        "price_setup": 2500.00,
        "price_monthly": 397.00,
        "summary": "Painel para gabinete, acompanhamento de demandas, metas e relatórios estratégicos.",
        "audience": "Gabinetes, mandatos e equipes institucionais",
        "features": [
            "Painel de demandas",
            "Acompanhamento de metas",
            "Relatórios executivos",
            "Base estratégica",
        ],
    },
]

# ============================================================
# APP
# ============================================================

app = Flask(__name__)
app.secret_key = SECRET_KEY

# ============================================================
# HTML BASE
# ============================================================

BASE_HTML = """
<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>{{ title }}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background: #f4f7fb;
      color: #0f172a;
    }
    .nav {
      background: #0f172a;
      color: white;
      padding: 14px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }
    .nav a {
      color: white;
      text-decoration: none;
      margin-right: 14px;
      font-weight: bold;
    }
    .brand {
      font-size: 20px;
      font-weight: bold;
    }
    .container {
      max-width: 1180px;
      margin: 0 auto;
      padding: 24px;
    }
    .hero, .panel, .card {
      background: white;
      border-radius: 14px;
      padding: 22px;
      box-shadow: 0 6px 22px rgba(15, 23, 42, 0.08);
      margin-bottom: 20px;
    }
    .hero h1 {
      margin-top: 0;
      font-size: 32px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 18px;
    }
    .card h3 {
      margin-top: 0;
    }
    .muted {
      color: #475569;
    }
    .badge {
      display: inline-block;
      padding: 6px 10px;
      border-radius: 999px;
      background: #e2e8f0;
      font-size: 12px;
      margin-right: 8px;
      margin-bottom: 8px;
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
    }
    .btn.secondary {
      background: #334155;
    }
    .btn.light {
      background: #e2e8f0;
      color: #0f172a;
    }
    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }
    @media (max-width: 900px) {
      .row { grid-template-columns: 1fr; }
    }
    label {
      display: block;
      font-weight: bold;
      margin-bottom: 6px;
      margin-top: 14px;
    }
    input, textarea, select {
      width: 100%;
      padding: 12px;
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      font-size: 14px;
    }
    textarea {
      min-height: 130px;
      resize: vertical;
    }
    .footer {
      text-align: center;
      color: #64748b;
      padding: 30px 20px 50px 20px;
    }
    .flash {
      background: #fef3c7;
      color: #92400e;
      border: 1px solid #fcd34d;
      border-radius: 10px;
      padding: 12px;
      margin-bottom: 16px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      background: white;
      border-radius: 12px;
      overflow: hidden;
    }
    th, td {
      text-align: left;
      padding: 12px;
      border-bottom: 1px solid #e2e8f0;
    }
    th {
      background: #f8fafc;
    }
    .ok {
      color: #166534;
      font-weight: bold;
    }
    .warn {
      color: #92400e;
      font-weight: bold;
    }
    .price-box {
      margin: 14px 0;
      padding: 14px;
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
    }
    .price-main {
      font-size: 28px;
      font-weight: bold;
      color: #16a34a;
      margin: 0;
    }
    .qr-box {
      margin-top: 18px;
      text-align: center;
    }
    .qr-box img {
      max-width: 260px;
      border-radius: 12px;
      border: 1px solid #ddd;
      padding: 10px;
      background: #fff;
    }
    .pix-key {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 12px;
      word-break: break-all;
      margin: 10px 0;
      font-weight: bold;
    }
  </style>
</head>
<body>
  <div class="nav">
    <div class="brand">IOTEC Factory Portal V2</div>
    <div>
      <a href="{{ url_for('home') }}">Home</a>
      <a href="{{ url_for('solutions_page') }}">Soluções prontas</a>
      <a href="{{ url_for('request_system') }}">Solicitar sistema</a>
      <a href="{{ url_for('payments_page') }}">Pagamento</a>
      {% if session.get("client_id") %}
        <a href="{{ url_for('client_dashboard') }}">Painel do cliente</a>
        <a href="{{ url_for('logout') }}">Sair</a>
      {% else %}
        <a href="{{ url_for('login') }}">Login</a>
      {% endif %}
    </div>
  </div>

  <div class="container">
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        {% for m in messages %}
          <div class="flash">{{ m }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    {{ body|safe }}
  </div>

  <div class="footer">
    {{ app_name }} • {{ now }}
  </div>
</body>
</html>
"""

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
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        whatsapp TEXT,
        password TEXT NOT NULL,
        organization TEXT,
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

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        product_slug TEXT NOT NULL,
        product_title TEXT NOT NULL,
        setup_price REAL NOT NULL,
        monthly_price REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'aguardando_pagamento',
        access_token TEXT,
        created_at TEXT NOT NULL,
        released_at TEXT,
        FOREIGN KEY(client_id) REFERENCES clients(id)
    )
    """)

    conn.commit()
    conn.close()

# ============================================================
# HELPERS
# ============================================================

def now_str() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def render_page(title: str, body: str):
    return render_template_string(
        BASE_HTML,
        title=title,
        body=body,
        app_name=APP_NAME,
        now=now_str(),
        session=session,
    )


def find_solution(slug: str) -> Optional[dict]:
    for item in SOLUTIONS:
        if item["slug"] == slug:
            return item
    return None


def get_current_client():
    client_id = session.get("client_id")
    if not client_id:
        return None
    conn = get_conn()
    client = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    conn.close()
    return client


def require_login():
    if not session.get("client_id"):
        flash("Faça login para acessar esta área.")
        return False
    return True

# ============================================================
# ROTAS
# ============================================================

@app.route("/")
def home():
    solution_cards = ""
    for item in SOLUTIONS:
        solution_cards += f"""
        <div class="card">
          <h3>{item['title']}</h3>
          <p class="muted">{item['summary']}</p>
          <p><span class="badge">{item['audience']}</span></p>
          <p><strong>Implantação:</strong> R$ {item['price_setup']:.2f}</p>
          <p><strong>Mensalidade:</strong> R$ {item['price_monthly']:.2f}</p>
          <a class="btn" href="{url_for('solution_detail', slug=item['slug'])}">Ver solução</a>
        </div>
        """

    body = f"""
    <div class="hero">
      <h1>Fábrica de Plataformas IOTEC</h1>
      <p class="muted">
        Soluções prontas e sistemas sob medida para gestão pública, gabinetes e operações institucionais.
      </p>
      <p>
        <a class="btn" href="{url_for('solutions_page')}">Explorar soluções prontas</a>
        <a class="btn secondary" href="{url_for('request_system')}">Solicitar sistema sob medida</a>
      </p>
    </div>

    <div class="row">
      <div class="panel">
        <h2>Soluções prontas</h2>
        <p class="muted">
          Produtos com estrutura inicial definida, implantação mais rápida e cobrança de mensalidade.
        </p>
      </div>
      <div class="panel">
        <h2>Sob medida</h2>
        <p class="muted">
          Você informa o problema, o setor e o tipo de plataforma desejada. A IOTEC avalia e estrutura a solução.
        </p>
      </div>
    </div>

    <div class="panel">
      <h2>Catálogo em destaque</h2>
      <div class="grid">
        {solution_cards}
      </div>
    </div>
    """
    return render_page(f"Home | {APP_NAME}", body)


@app.route("/solucoes")
def solutions_page():
    cards = ""
    for item in SOLUTIONS:
        features_html = "".join(f"<li>{f}</li>" for f in item["features"])
        cards += f"""
        <div class="card">
          <h3>{item['title']}</h3>
          <p class="muted">{item['summary']}</p>
          <p><strong>Público:</strong> {item['audience']}</p>
          <p><strong>Implantação:</strong> R$ {item['price_setup']:.2f}</p>
          <p><strong>Mensalidade:</strong> R$ {item['price_monthly']:.2f}</p>
          <ul>{features_html}</ul>
          <a class="btn" href="{url_for('solution_detail', slug=item['slug'])}">Detalhes</a>
          <a class="btn secondary" href="{url_for('buy_solution', slug=item['slug'])}">Contratar</a>
        </div>
        """

    body = f"""
    <div class="panel">
      <h1>Soluções prontas</h1>
      <p class="muted">
        Escolha uma solução pronta, crie seu acesso e siga para contratação.
      </p>
    </div>

    <div class="grid">
      {cards}
    </div>
    """
    return render_page(f"Soluções prontas | {APP_NAME}", body)


@app.route("/solucoes/<slug>")
def solution_detail(slug: str):
    item = find_solution(slug)
    if not item:
        return "Solução não encontrada.", 404

    features_html = "".join(f"<li>{f}</li>" for f in item["features"])

    body = f"""
    <div class="panel">
      <h1>{item['title']}</h1>
      <p class="muted">{item['summary']}</p>
      <p><strong>Público-alvo:</strong> {item['audience']}</p>
      <p><strong>Implantação:</strong> R$ {item['price_setup']:.2f}</p>
      <p><strong>Mensalidade:</strong> R$ {item['price_monthly']:.2f}</p>

      <h3>Recursos principais</h3>
      <ul>{features_html}</ul>

      <p>
        <a class="btn" href="{url_for('buy_solution', slug=item['slug'])}">Contratar agora</a>
        <a class="btn light" href="{url_for('solutions_page')}">Voltar</a>
      </p>
    </div>
    """
    return render_page(f"{item['title']} | {APP_NAME}", body)


@app.route("/solicitar-sistema", methods=["GET", "POST"])
def request_system():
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
            flash("Preencha nome, e-mail e descrição do problema.")
            return redirect(url_for("request_system"))

        conn = get_conn()
        conn.execute("""
            INSERT INTO custom_requests (
                name, email, whatsapp, organization, sector, problem_description,
                desired_modules, budget_range, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, email, whatsapp, organization, sector, problem_description,
            desired_modules, budget_range, now_str()
        ))
        conn.commit()
        conn.close()

        flash("Solicitação registrada com sucesso.")
        return redirect(url_for("request_system"))

    body = f"""
    <div class="panel">
      <h1>Solicitar sistema sob medida</h1>
      <p class="muted">
        Descreva o problema, o tipo de plataforma necessária e o contexto de uso.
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

        <label>Descreva o problema</label>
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
    """
    return render_page(f"Solicitar sistema | {APP_NAME}", body)


@app.route("/cadastro", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        whatsapp = request.form.get("whatsapp", "").strip()
        password = request.form.get("password", "").strip()
        organization = request.form.get("organization", "").strip()

        if not name or not email or not password:
            flash("Preencha nome, e-mail e senha.")
            return redirect(url_for("register"))

        conn = get_conn()
        existing = conn.execute("SELECT id FROM clients WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("Já existe um cliente com esse e-mail.")
            return redirect(url_for("register"))

        conn.execute("""
            INSERT INTO clients (name, email, whatsapp, password, organization, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, whatsapp, password, organization, now_str()))
        conn.commit()
        conn.close()

        flash("Cadastro realizado. Agora faça login.")
        return redirect(url_for("login"))

    body = f"""
    <div class="panel">
      <h1>Criar conta de cliente</h1>
      <form method="post">
        <label>Nome</label>
        <input name="name" required>

        <label>E-mail</label>
        <input name="email" type="email" required>

        <label>WhatsApp</label>
        <input name="whatsapp">

        <label>Órgão / empresa</label>
        <input name="organization">

        <label>Senha</label>
        <input name="password" type="password" required>

        <p style="margin-top:16px;">
          <button class="btn" type="submit">Criar conta</button>
        </p>
      </form>
    </div>
    """
    return render_page(f"Cadastro | {APP_NAME}", body)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        conn = get_conn()
        client = conn.execute(
            "SELECT * FROM clients WHERE email = ? AND password = ?",
            (email, password)
        ).fetchone()
        conn.close()

        if not client:
            flash("Login inválido.")
            return redirect(url_for("login"))

        session["client_id"] = client["id"]
        session["client_name"] = client["name"]
        flash("Login realizado com sucesso.")
        return redirect(url_for("client_dashboard"))

    body = f"""
    <div class="panel">
      <h1>Login do cliente</h1>
      <form method="post">
        <label>E-mail</label>
        <input name="email" type="email" required>

        <label>Senha</label>
        <input name="password" type="password" required>

        <p style="margin-top:16px;">
          <button class="btn" type="submit">Entrar</button>
          <a class="btn light" href="{url_for('register')}">Criar conta</a>
        </p>
      </form>
    </div>
    """
    return render_page(f"Login | {APP_NAME}", body)


@app.route("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.")
    return redirect(url_for("home"))


@app.route("/comprar/<slug>")
def buy_solution(slug: str):
    item = find_solution(slug)
    if not item:
        return "Solução não encontrada.", 404

    client = get_current_client()
    if not client:
        flash("Crie sua conta ou faça login antes de contratar.")
        return redirect(url_for("login"))

    conn = get_conn()
    order = conn.execute("""
        SELECT * FROM orders
        WHERE client_id = ? AND product_slug = ?
        ORDER BY id DESC
        LIMIT 1
    """, (client["id"], slug)).fetchone()

    if not order:
        conn.execute("""
            INSERT INTO orders (
                client_id, product_slug, product_title,
                setup_price, monthly_price, status, access_token, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            client["id"],
            item["slug"],
            item["title"],
            item["price_setup"],
            item["price_monthly"],
            "aguardando_pagamento",
            secrets.token_hex(16),
            now_str(),
        ))
        conn.commit()

        order = conn.execute("""
            SELECT * FROM orders
            WHERE client_id = ? AND product_slug = ?
            ORDER BY id DESC
            LIMIT 1
        """, (client["id"], slug)).fetchone()

    conn.close()

    qr_img = QR_CODES.get(slug, "")
    valor_implantacao = f"R$ {item['price_setup']:.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    body = f"""
    <div class="panel">
      <h1>Contratação: {item['title']}</h1>

      <p><strong>Cliente:</strong> {client['name']}</p>
      <p><strong>Pedido:</strong> #{order['id']}</p>
      <p><strong>Status:</strong> <span class="warn">{order['status']}</span></p>

      <div class="price-box">
        <p><strong>Valor da Implantação</strong></p>
        <p class="price-main">{valor_implantacao}</p>
        <p class="muted" style="margin-bottom:0;">
          Mensalidade contratada separadamente após ativação: R$ {item['price_monthly']:.2f}
        </p>
      </div>

      <h3>Pagamento via Pix</h3>
      <p><strong>Titular:</strong> {PIX_TITULAR}</p>
      <p><strong>Banco:</strong> {PIX_BANCO}</p>

      <div class="qr-box">
        <img src="{qr_img}" alt="QR Code Pix">
      </div>

      <p style="margin-top:18px;"><strong>Chave Pix</strong></p>
      <div class="pix-key" id="pix-chave">{PIX_CHAVE}</div>

      <p>
        <button onclick="copiarPix()" class="btn secondary">Copiar chave Pix</button>
      </p>

      <p class="muted">
        Após o pagamento, clique em "Informar pagamento".
      </p>

      <p>
        <a class="btn" href="{url_for('mark_payment', order_id=order['id'])}">Informar pagamento</a>
        <a class="btn light" href="{url_for('client_dashboard')}">Voltar ao painel</a>
      </p>
    </div>

    <script>
    function copiarPix() {{
      const chave = document.getElementById("pix-chave").innerText;
      navigator.clipboard.writeText(chave).then(function() {{
        alert("Chave Pix copiada com sucesso.");
      }});
    }}
    </script>
    """
    return render_page(f"Contratar | {APP_NAME}", body)


@app.route("/pagamentos")
def payments_page():
    body = f"""
    <div class="panel">
      <h1>Pagamento</h1>
      <p class="muted">
        Nesta versão, o pagamento está estruturado com QR Code por produto e confirmação posterior.
      </p>

      <table>
        <tr><th>Campo</th><th>Valor</th></tr>
        <tr><td>Titular</td><td>{PIX_TITULAR}</td></tr>
        <tr><td>Banco</td><td>{PIX_BANCO}</td></tr>
        <tr><td>Chave Pix</td><td>{PIX_CHAVE}</td></tr>
      </table>
    </div>
    """
    return render_page(f"Pagamento | {APP_NAME}", body)


@app.route("/pagamento/informar/<int:order_id>")
def mark_payment(order_id: int):
    if not require_login():
        return redirect(url_for("login"))

    client = get_current_client()
    conn = get_conn()
    order = conn.execute(
        "SELECT * FROM orders WHERE id = ? AND client_id = ?",
        (order_id, client["id"])
    ).fetchone()

    if not order:
        conn.close()
        flash("Pedido não encontrado.")
        return redirect(url_for("client_dashboard"))

    conn.execute(
        "UPDATE orders SET status = ? WHERE id = ?",
        ("pagamento_informado", order_id)
    )
    conn.commit()
    conn.close()

    flash("Pagamento informado. A liberação pode ser realizada após conferência.")
    return redirect(url_for("client_dashboard"))


@app.route("/liberar/<int:order_id>")
def release_access(order_id: int):
    conn = get_conn()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not order:
        conn.close()
        return "Pedido não encontrado.", 404

    conn.execute("""
        UPDATE orders
        SET status = ?, released_at = ?
        WHERE id = ?
    """, ("liberado", now_str(), order_id))
    conn.commit()
    conn.close()

    return redirect(url_for("release_success", order_id=order_id))


@app.route("/liberacao/sucesso/<int:order_id>")
def release_success(order_id: int):
    conn = get_conn()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()

    if not order:
        return "Pedido não encontrado.", 404

    access_url = url_for("client_access", token=order["access_token"], _external=True)

    body = f"""
    <div class="panel">
      <h1>Acesso liberado</h1>
      <p><strong>Pedido:</strong> #{order['id']}</p>
      <p><strong>Produto:</strong> {order['product_title']}</p>
      <p><strong>Status:</strong> <span class="ok">{order['status']}</span></p>
      <p><strong>URL de acesso:</strong></p>
      <p><a class="btn" href="{access_url}">Entrar no ambiente liberado</a></p>
      <p class="muted">{access_url}</p>
    </div>
    """
    return render_page(f"Liberação concluída | {APP_NAME}", body)


@app.route("/acesso/<token>")
def client_access(token: str):
    conn = get_conn()
    order = conn.execute("""
        SELECT o.*, c.name AS client_name, c.organization
        FROM orders o
        LEFT JOIN clients c ON c.id = o.client_id
        WHERE o.access_token = ?
    """, (token,)).fetchone()
    conn.close()

    if not order:
        return "Acesso inválido.", 404

    if order["status"] != "liberado":
        return "Acesso ainda não liberado.", 403

    body = f"""
    <div class="panel">
      <h1>Ambiente do cliente</h1>
      <p><strong>Cliente:</strong> {order['client_name'] or 'Cliente'}</p>
      <p><strong>Organização:</strong> {order['organization'] or 'Não informada'}</p>
      <p><strong>Produto:</strong> {order['product_title']}</p>
      <p><strong>Status:</strong> <span class="ok">{order['status']}</span></p>

      <div class="hero">
        <h2>Área provisionada</h2>
        <p class="muted">
          Aqui entra depois o módulo real do cliente, dashboards, painéis e dados liberados.
        </p>
      </div>
    </div>
    """
    return render_page(f"Acesso do cliente | {APP_NAME}", body)


@app.route("/cliente")
def client_dashboard():
    if not require_login():
        return redirect(url_for("login"))

    client = get_current_client()
    conn = get_conn()
    orders = conn.execute("""
        SELECT * FROM orders
        WHERE client_id = ?
        ORDER BY id DESC
    """, (client["id"],)).fetchall()
    conn.close()

    rows = ""
    if orders:
        for o in orders:
            access_link = ""
            if o["status"] == "liberado":
                access_url = url_for("client_access", token=o["access_token"])
                access_link = f'<a class="btn light" href="{access_url}">Acessar</a>'
            elif o["status"] in ("aguardando_pagamento", "pagamento_informado"):
                access_link = f'<a class="btn light" href="{url_for("buy_solution", slug=o["product_slug"])}">Ver pagamento</a>'

            rows += f"""
            <tr>
              <td>#{o['id']}</td>
              <td>{o['product_title']}</td>
              <td>{o['status']}</td>
              <td>{o['created_at']}</td>
              <td>{access_link}</td>
            </tr>
            """
    else:
        rows = "<tr><td colspan='5'>Nenhum pedido ainda.</td></tr>"

    body = f"""
    <div class="panel">
      <h1>Painel do cliente</h1>
      <p><strong>Nome:</strong> {client['name']}</p>
      <p><strong>E-mail:</strong> {client['email']}</p>
      <p><strong>Organização:</strong> {client['organization'] or 'Não informada'}</p>
    </div>

    <div class="panel">
      <h2>Meus pedidos</h2>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Produto</th>
            <th>Status</th>
            <th>Criado em</th>
            <th>Ação</th>
          </tr>
        </thead>
        <tbody>
          {rows}
        </tbody>
      </table>
    </div>

    <div class="panel">
      <a class="btn" href="{url_for('solutions_page')}">Explorar soluções</a>
      <a class="btn secondary" href="{url_for('request_system')}">Solicitar sistema sob medida</a>
    </div>
    """
    return render_page(f"Painel do cliente | {APP_NAME}", body)


@app.route("/api/health")
def api_health():
    return jsonify({
        "ok": True,
        "app": APP_NAME,
        "time": now_str(),
        "db_exists": DB_PATH.exists(),
        "solutions_count": len(SOLUTIONS),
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
    print(f"Portal: http://{HOST}:{PORT}")
    print("=" * 70)
    app.run(host=HOST, port=PORT, debug=True)


if __name__ == "__main__":
    main()