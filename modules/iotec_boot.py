# ============================================================
# BOOT OFICIAL DO ECOSSISTEMA IOTEC
# ============================================================

import os
import sys
import tkinter as tk


# ------------------------------------------------
# INICIALIZAÇÃO DO NÚCLEO
# ------------------------------------------------
def iniciar_nucleo():
    print("🧠 Núcleo IOTEC iniciado")


# ------------------------------------------------
# INTERFACE PRINCIPAL
# ------------------------------------------------
def iniciar_interface():

    root = tk.Tk()

    root.title("IOTEC GLOBAL COMMAND")
    root.attributes("-fullscreen", True)

    root.configure(bg="black")

    titulo = tk.Label(
        root,
        text="IOTEC GLOBAL COMMAND CENTER",
        font=("Arial", 40),
        fg="cyan",
        bg="black"
    )

    titulo.pack(pady=40)

    painel = tk.Label(
        root,
        text="Sistema carregado com sucesso",
        font=("Arial", 20),
        fg="white",
        bg="black"
    )

    painel.pack()

    root.mainloop()


# ------------------------------------------------
# BOOT
# ------------------------------------------------
def boot():

    print("🚀 Iniciando Ecossistema IOTEC")

    iniciar_nucleo()

    iniciar_interface()


# ------------------------------------------------
if __name__ == "__main__":
    boot()