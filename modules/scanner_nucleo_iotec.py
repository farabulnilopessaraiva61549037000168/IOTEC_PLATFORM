import os

BASE_DIR = os.getcwd()

print("\n======================================")
print(" SCANNER DO NÚCLEO DA PLATAFORMA")
print("======================================\n")

diretorios_interessantes = []
scripts_encontrados = []
interfaces = []

keywords_interface = [
    "flask",
    "fastapi",
    "tkinter",
    "streamlit",
    "gradio",
    "uvicorn",
    "app.run",
    "if __name__",
    "main("
]

for root, dirs, files in os.walk(BASE_DIR):

    for file in files:

        if file.endswith(".py"):

            caminho = os.path.join(root, file)
            scripts_encontrados.append(caminho)

            try:
                with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                    conteudo = f.read().lower()

                    for k in keywords_interface:
                        if k in conteudo:
                            interfaces.append(caminho)
                            break

            except:
                pass

print("TOTAL DE SCRIPTS PYTHON:", len(scripts_encontrados))
print("\n")

print("======== SCRIPTS ENCONTRADOS ========")

for s in scripts_encontrados:
    print(s)

print("\n")

print("======== POSSÍVEIS INTERFACES ========")

for i in interfaces:
    print(i)

print("\n")

print("======== DIRETÓRIOS PRINCIPAIS ========")

for d in os.listdir(BASE_DIR):

    if os.path.isdir(d):
        print(d)

print("\nSCAN FINALIZADO\n")