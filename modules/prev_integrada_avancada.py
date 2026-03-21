# módulo: prev_integrada_avancada.py
# Autor: Núcleo Inteligente
# Função: Comunicação segura entre módulos, prevenção de falhas, simulação de cenários hostis, logs automáticos e HTTP integrado

import time
import random
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import json

# --- Definição dos módulos críticos ---
class ModuloCritico:
    def __init__(self, nome):
        self.nome = nome
        self.status = "OK"
        self.comunicacao_nucleo = True
        self.alertas = []

    def enviar_dados(self, dados):
        """Envia dados para o núcleo, simulando possíveis falhas"""
        if not self.comunicacao_nucleo or random.random() < 0.05:
            alerta = f"Falha de comunicação detectada no módulo {self.nome}"
            self.alertas.append(alerta)
            return False
        return True

    def receber_dados(self, dados):
        """Recebe dados do núcleo e verifica integridade"""
        if random.random() < 0.03:
            alerta = f"Dado corrompido recebido no módulo {self.nome}"
            self.alertas.append(alerta)
            return False
        return True

# --- Núcleo principal ---
class Nucleo:
    def __init__(self):
        self.modulos = []
        self.logs = []

    def registrar_modulo(self, modulo):
        self.modulos.append(modulo)
        self.logs.append(f"Módulo registrado: {modulo.nome}")

    def monitorar_comunicacao(self):
        """Checa comunicação de todos os módulos e gera logs"""
        resultados = []
        for modulo in self.modulos:
            envio = modulo.enviar_dados({"teste": True})
            recebimento = modulo.receber_dados({"teste": True})
            if not envio or not recebimento:
                alerta = modulo.alertas[-1]
                resultados.append(alerta)
                self.logs.append(f"[ALERTA] {alerta}")
        return resultados

    def simular_ambiente_hostil(self, ciclos=5):
        """Simula condições hostis para testar resiliência do sistema"""
        for i in range(ciclos):
            for modulo in self.modulos:
                modulo.comunicacao_nucleo = random.random() >= 0.1
            self.monitorar_comunicacao()
            time.sleep(1)

# --- HTTP Server para interface do núcleo ---
class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status":
            status_modulos = {m.nome: m.status for m in nucleo.modulos}
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "modulos": status_modulos,
                "logs": nucleo.logs[-10:]  # últimos 10 logs
            }).encode())
        else:
            self.send_response(404)
            self.end_headers()

def iniciar_http(port=8080):
    server = HTTPServer(("0.0.0.0", port), RequestHandler)
    print(f"[INFO] HTTP do núcleo ativo na porta {port}")
    server.serve_forever()

# --- Inicialização ---
if __name__ == "__main__":
    nucleo = Nucleo()
    # Cadastro de módulos críticos
    nucleo.registrar_modulo(ModuloCritico("Piloto"))
    nucleo.registrar_modulo(ModuloCritico("Instrumentos"))
    nucleo.registrar_modulo(ModuloCritico("TorresControle"))

    # Thread para HTTP do núcleo
    http_thread = threading.Thread(target=iniciar_http, args=(8080,), daemon=True)
    http_thread.start()

    # Simulação contínua de ambiente hostil
    while True:
        nucleo.simular_ambiente_hostil(ciclos=3)
        print("[INFO] Ciclo de monitoramento concluído. Logs recentes:")
        for log in nucleo.logs[-5:]:
            print(log)
        time.sleep(5)
