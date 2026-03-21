# módulo: nucleo_perfis_coringa.py
# Autor: Núcleo Inteligente
# Função: Integra perfis de usuários e biblioteca coringa automática
# Observação: Execução isolada, aguardando próximas ordens

import time
import random
import threading
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# --- Biblioteca Coringa ---
class BibliotecaCoringa:
    def __init__(self):
        self.recursos = {}  # armazena referências, fundamentos e códigos prontos

    def buscar_recurso(self, tema):
        """Busca recurso baseado em tema; baixa automaticamente se não existir"""
        if tema not in self.recursos:
            # Simulação de download / criação do recurso
            self.recursos[tema] = f"Recurso coringa para {tema} carregado automaticamente"
        return self.recursos[tema]

# --- Perfis de usuário ---
class PerfilUsuario:
    def __init__(self, nome, cargo, area):
        self.nome = nome
        self.cargo = cargo
        self.area = area
        self.acesso_modulos = []

    def acessar_modulo(self, modulo):
        self.acesso_modulos.append(modulo)
        return f"{self.nome} ({self.cargo}) acessou o módulo {modulo.nome}"

# --- Módulos críticos ---
class ModuloCritico:
    def __init__(self, nome):
        self.nome = nome
        self.status = "OK"
        self.alertas = []

    def verificar(self):
        """Simula checagem de integridade"""
        if random.random() < 0.05:
            alerta = f"Alerta crítico no módulo {self.nome}"
            self.alertas.append(alerta)
            return alerta
        return f"Módulo {self.nome} OK"

# --- Núcleo principal ---
class Nucleo:
    def __init__(self):
        self.modulos = []
        self.perfis = []
        self.biblioteca = BibliotecaCoringa()
        self.logs = []

    def registrar_modulo(self, modulo):
        self.modulos.append(modulo)
        self.logs.append(f"Módulo registrado: {modulo.nome}")

    def registrar_perfil(self, perfil):
        self.perfis.append(perfil)
        self.logs.append(f"Perfil registrado: {perfil.nome} ({perfil.cargo})")

    def acionar_perfil(self, perfil_nome, modulo_nome):
        perfil = next((p for p in self.perfis if p.nome == perfil_nome), None)
        modulo = next((m for m in self.modulos if m.nome == modulo_nome), None)
        if perfil and modulo:
            resultado = perfil.acessar_modulo(modulo)
            self.logs.append(resultado)
            return resultado
        return "Perfil ou módulo não encontrado"

    def acessar_biblioteca(self, tema):
        recurso = self.biblioteca.buscar_recurso(tema)
        self.logs.append(f"Biblioteca coringa acessada: {tema}")
        return recurso

# --- HTTP Server ---
class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status":
            status_modulos = {m.nome: m.status for m in nucleo.modulos}
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "modulos": status_modulos,
                "logs": nucleo.logs[-10:]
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

    # Registro de módulos
    nucleo.registrar_modulo(ModuloCritico("Financeiro"))
    nucleo.registrar_modulo(ModuloCritico("Jurídico"))
    nucleo.registrar_modulo(ModuloCritico("Engenharia"))

    # Registro de perfis
    nucleo.registrar_perfil(PerfilUsuario("Alice", "Gerente", "Financeiro"))
    nucleo.registrar_perfil(PerfilUsuario("Bob", "Economista", "Mercado"))
    nucleo.registrar_perfil(PerfilUsuario("Clara", "Secretária", "Administração"))

    # Thread para HTTP do núcleo
    http_thread = threading.Thread(target=iniciar_http, args=(8080,), daemon=True)
    http_thread.start()

    # Execução de teste isolado
    while True:
        # Checagem dos módulos
        for modulo in nucleo.modulos:
            print(modulo.verificar())

        # Teste de perfis e biblioteca coringa
        print(nucleo.acionar_perfil("Alice", "Financeiro"))
        print(nucleo.acessar_biblioteca("Multipolaridade Econômica"))

        time.sleep(5)
