# run.py
# BOTÃO DE LIGAR DO NÚCLEO

import os
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8080

def iniciar_nucleo():
    print("\n==============================")
    print("   NÚCLEO INSTITUCIONAL ATIVO")
    print("==============================")
    print(f"Iniciado em: {datetime.now()}")
    print(f"HTTP ativo em: http://{HOST}:{PORT}")
    print("==============================\n")

def abrir_interface():
    webbrowser.open(f"http://{HOST}:{PORT}")

def main():
    iniciar_nucleo()

    server = HTTPServer((HOST, PORT), SimpleHTTPRequestHandler)

    print("[NUCLEO] Abrindo ambiente institucional...")
    abrir_interface()

    print("[NUCLEO] Sistema online (24h modo local)")
    server.serve_forever()


if __name__ == "__main__":
    main()
