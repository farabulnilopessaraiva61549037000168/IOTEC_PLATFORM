# META-CONSOLE DO NÚCLEO

class MetaConsole:

    def __init__(self):
        self.identity = None
        self.mode = "assistido"
        self.base_version = "core"

    # -------------------------
    # Identidade
    # -------------------------
    def definir_setor(self, setor):
        self.identity = setor
        print(f"[IDENTITY] Setor detectado: {setor}")

    # -------------------------
    # Transformação
    # -------------------------
    def transformar(self, base, modo):
        self.base_version = base
        self.mode = modo

        print("\n[TRANSFORMATION ENGINE]")
        print(f"Base: {base}")
        print(f"Setor: {self.identity}")
        print(f"Modo: {modo}")

    # -------------------------
    # Autonomia
    # -------------------------
    def ativar_autonomia(self):
        print("\n[AUTONOMY ENGINE]")
        print("Versão autônoma ativada.")
        print("Núcleo operando com decisão adaptativa.")

    # -------------------------
    # Status Geral
    # -------------------------
    def status(self):
        print("\n===== META STATUS =====")
        print(f"Base: {self.base_version}")
        print(f"Setor: {self.identity}")
        print(f"Modo: {self.mode}")
