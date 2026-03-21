# institutional_gateway.py
# Gateway Institucional do Núcleo IOTEC

from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
import json

PORT = 8080


# =========================
# PERFIS INSTITUCIONAIS
# =========================

PROFILES = {
    "gerente": {
        "titulo": "Ambiente Bancário Institucional",
        "descricao": """
        Painel preparado para análise técnica, avaliação de risco,
        projeções financeiras e entendimento estratégico da plataforma.
        """
    },
    "economista": {
        "titulo": "Ambiente Econômico Analítico",
        "descricao": """
        Modelos de multipolaridade econômica, projeções de mercado
        e simulações macroeconômicas assistidas pelo núcleo.
        """
    },
    "gestor_publico": {
        "titulo": "Ambiente de Gestão Pública",
        "descricao": """
        Planejamento estratégico, otimização administrativa
        e análise de impacto social baseada em dados.
        """
    },
    "auditor": {
        "titulo": "Ambiente de Auditoria Técnica",
        "descricao": """
        Indicadores oficiais do núcleo, métricas operacionais,
        rastreabilidade e avaliação de confiabilidade.
        """
    }
}


# =========================
# HTML BASE
# =========================

def render_page(title, content):
    return f"""
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{
                background:#0f172a;
                color:white;
                font-family:Arial;
                margin:40px;
            }}
            .card {{
                background:#1e293b;
                padding:25px;
                border-radius:10px;
                margin-bottom:20px;
            }}
            a {{
                color:#38bdf8;
                text-decoration:none;
            }}
        </style>
    </head>
    <body>
        <h1>PLATAFORMA IOTEC — Núcleo Institucional</h1>
        <p>Ambiente técnico preparado automaticamente.</p>
        {content}
        <hr>
        <small>Gerado em {datetime.now()}</small>
    </body>
    </html>
    """


# =========================
# SERVIDOR HTTP
# =========================

class InstitutionalHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        path = self.path.replace("/", "")

        # Página inicial
        if path == "":
            content = "<div class='card'><h2>Selecione o Ambiente</h2>"

            for perfil in PROFILES:
                content += f"<p><a href='/{perfil}'>{perfil.upper()}</a></p>"

            content += "</div>"

            self.respond(render_page("Gateway Institucional", content))
            return

        # Perfis
        if path in PROFILES:
            perfil = PROFILES[path]

            content = f"""
            <div class='card'>
                <h2>{perfil['titulo']}</h2>
                <p>{perfil['descricao']}</p>
            </div>

            <div class='card'>
                <h3>Status do Núcleo</h3>
                <p>✔ Sistema operacional</p>
                <p>✔ Modelos ativos</p>
                <p>✔ Auditoria habilitada</p>
                <p>✔ Ambiente institucional pronto</p>
            </div>
            """

            self.respond(render_page(perfil["titulo"], content))
            return

        self.send_error(404)

    def respond(self, html):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))


# =========================
# START
# =========================

def start_gateway():
    server = HTTPServer(("localhost", PORT), InstitutionalHandler)
    print(f"\nGateway institucional ativo:")
    print(f"http://localhost:{PORT}\n")
    server.serve_forever()


if __name__ == "__main__":
    start_gateway()
