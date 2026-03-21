# adaptive_gateway.py
# Adaptive Gateway do Núcleo com Autocarregamento de Bibliotecas
# Último módulo do momento

import http.server
import socketserver
from datetime import datetime
from auto_library_loader import load_libraries  # Importa o módulo coringa

PORT = 8080  # HTTP fixo para acesso

# ==========================
# GESTÃO DE ESPECIALISTAS
# ==========================

SPECIALTY_ROLES = [
    "neurocientista",
    "engenheiro civil",
    "economista",
    "jurista",
    "investidor institucional",
    "administrador público",
    "prefeito",
    "secretario",
    "governador",
    "ministro"
]

# ==========================
# SERVIDOR HTTP SIMPLES
# ==========================

class AdaptiveRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        response = """
        <html>
        <head><title>Adaptive Gateway - Núcleo</title></head>
        <body>
        <h2>Adaptive Gateway do Núcleo</h2>
        <p>Digite sua especialidade na URL como ?role=nome_da_especialidade</p>
        <p>Exemplo: http://localhost:{}/?role=economista</p>
        </body>
        </html>
        """.format(PORT)
        self.wfile.write(response.encode("utf-8"))

    def log_message(self, format, *args):
        # Sobrescreve log para simplificar saída
        print("[%s] %s" % (datetime.now(), format % args))


# ==========================
# FUNÇÃO DE INICIALIZAÇÃO DO NÚCLEO
# ==========================

def start_adaptive_gateway(specialty):
    specialty = specialty.lower()
    if specialty not in SPECIALTY_ROLES:
        print(f"[{datetime.now()}] Especialidade '{specialty}' não reconhecida. Carregando padrão genérico.")
    
    print(f"[{datetime.now()}] Iniciando Adaptive Gateway para: {specialty}")
    
    # Autocarregamento das bibliotecas específicas da especialidade
    loaded_libs = load_libraries(specialty)
    
    # Inicialização do servidor HTTP para acesso
    handler = AdaptiveRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"[{datetime.now()}] Servidor HTTP adaptativo rodando na porta {PORT}.")
        print(f"[{datetime.now()}] Ambiente pronto com bibliotecas: {list(loaded_libs.keys())}")
        print(f"[{datetime.now()}] Pressione CTRL+C para parar.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"[{datetime.now()}] Servidor interrompido manualmente. Encerrando.")

# ==========================
# EXECUÇÃO INTERATIVA
# ==========================

if __name__ == "__main__":
    print("=== Adaptive Gateway do Núcleo ===")
    specialty = input("Digite sua especialidade: ")
    start_adaptive_gateway(specialty)
