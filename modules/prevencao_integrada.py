# módulo: prevenção_integrada.py
# Autor: Núcleo Inteligente
# Função: Monitoramento de comunicação entre módulos, prevenção de falhas críticas e simulação de cenários hostis

import time
import random

class ModuloCritico:
    def __init__(self, nome):
        self.nome = nome
        self.status = "OK"
        self.comunicacao_nucleo = True
        self.alertas = []

    def enviar_dados(self, dados):
        """Envia dados para o núcleo, simulando possíveis falhas de comunicação"""
        if not self.comunicacao_nucleo or random.random() < 0.05:
            self.alertas.append(f"Falha de comunicação detectada no módulo {self.nome}")
            return False
        return True

    def receber_dados(self, dados):
        """Recebe dados do núcleo e verifica integridade"""
        if random.random() < 0.03:
            self.alertas.append(f"Dado corrompido recebido no módulo {self.nome}")
            return False
        return True

class Nucleo:
    def __init__(self):
        self.modulos = []

    def registrar_modulo(self, modulo):
        self.modulos.append(modulo)
        print(f"Módulo registrado: {modulo.nome}")

    def monitorar_comunicacao(self):
        """Checa a comunicação de todos os módulos"""
        for modulo in self.modulos:
            if not modulo.enviar_dados({"teste": True}):
                print(f"[ALERTA] {modulo.alertas[-1]}")
            if not modulo.receber_dados({"teste": True}):
                print(f"[ALERTA] {modulo.alertas[-1]}")

    def simular_ambiente_hostil(self, ciclos=5):
        """Simula condições hostis para testar resiliência do sistema"""
        print("Iniciando simulação de ambiente hostil...")
        for i in range(ciclos):
            print(f"Ciclo {i+1}/{ciclos}")
            for modulo in self.modulos:
                # Pequenas chances de falha e recuperação automática
                if random.random() < 0.1:
                    modulo.comunicacao_nucleo = False
                else:
                    modulo.comunicacao_nucleo = True
            self.monitorar_comunicacao()
            time.sleep(1)
        print("Simulação concluída.")

# Exemplo de uso:
if __name__ == "__main__":
    nucleo = Nucleo()
    modulo_a = ModuloCritico("Piloto")
    modulo_b = ModuloCritico("Instrumentos")
    modulo_c = ModuloCritico("TorresControle")

    nucleo.registrar_modulo(modulo_a)
    nucleo.registrar_modulo(modulo_b)
    nucleo.registrar_modulo(modulo_c)

    # Simulação completa
    nucleo.simular_ambiente_hostil(ciclos=10)
