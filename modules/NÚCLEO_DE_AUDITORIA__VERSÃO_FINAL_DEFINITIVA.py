# ============================================================
# NÚCLEO DE AUDITORIA – VERSÃO FINAL DEFINITIVA
# Objetivo: Auditoria completa, perguntas/respostas inteligentes,
#           prevenção de erros, adaptação de interlocutor e logs.
# ============================================================

import datetime
import json
import random

# ============================================================
# MÓDULO: Auditoria
# ============================================================
class Auditoria:
    def __init__(self):
        self.documentos = {}
        self.logs = []
        self.perguntas_respostas = {}
        self.parametros_criticos = {}

    def adicionar_documento(self, id_doc, conteudo):
        self.documentos[id_doc] = conteudo
        self.registrar_log(f"Documento {id_doc} adicionado.")

    def registrar_log(self, mensagem):
        timestamp = datetime.datetime.now().isoformat()
        self.logs.append({"timestamp": timestamp, "mensagem": mensagem})

    def responder(self, pergunta):
        pergunta_lower = pergunta.lower()
        resposta = self.perguntas_respostas.get(pergunta_lower)
        if resposta:
            self.registrar_log(f"Pergunta respondida: {pergunta}")
            return resposta
        else:
            self.registrar_log(f"Pergunta sem correspondência: {pergunta}")
            return "Pode fornecer mais informações para análise precisa?"

    def verificar_parametro(self, parametro, valor):
        critico = self.parametros_criticos.get(parametro)
        if critico:
            if valor > critico['max'] or valor < critico['min']:
                self.registrar_log(f"Alerta crítico: {parametro} = {valor}")
                return False
        return True

# ============================================================
# MÓDULO: AdaptacaoInterlocutor
# ============================================================
class AdaptacaoInterlocutor:
    def __init__(self, auditoria_module):
        self.auditoria = auditoria_module
        self.perfil_interlocutor = None

    def avaliar_perfil(self, pergunta):
        termos_tecnicos = ['modulo', 'compliance', 'rastreamento', 'parametro', 'auditoria', 'laudo']
        count = sum(1 for termo in termos_tecnicos if termo in pergunta.lower())
        if count >= 3:
            self.perfil_interlocutor = 'avancado'
        elif count in [1, 2]:
            self.perfil_interlocutor = 'intermediario'
        else:
            self.perfil_interlocutor = 'basico'

    def responder_pergunta(self, pergunta):
        self.avaliar_perfil(pergunta)
        resposta = self.auditoria.responder(pergunta)
        if self.perfil_interlocutor == 'basico':
            return f"Explicação simplificada: {resposta}"
        elif self.perfil_interlocutor == 'intermediario':
            return f"Explicação intermediária: {resposta}"
        else:
            return f"Resposta técnica completa: {resposta}"

# ============================================================
# MÓDULO: MotorPerguntas
# ============================================================
class MotorPerguntas:
    def __init__(self):
        self.seeds = {}

    def adicionar_seed(self, pergunta, resposta):
        self.seeds[pergunta.lower()] = resposta

    def gerar_resposta(self, pergunta):
        pergunta_lower = pergunta.lower()
        if pergunta_lower in self.seeds:
            return self.seeds[pergunta_lower]
        else:
            return "Preciso de mais detalhes para fornecer a resposta adequada."

# ============================================================
# NÚCLEO FINAL: Integração completa
# ============================================================
class NucleoFinal:
    def __init__(self):
        self.auditoria = Auditoria()
        self.adaptador = AdaptacaoInterlocutor(self.auditoria)
        self.motor_perguntas = MotorPerguntas()

    # Documentos
    def adicionar_documento(self, id_doc, conteudo):
        self.auditoria.adicionar_documento(id_doc, conteudo)

    # Seeds de perguntas/respostas
    def adicionar_seed_pergunta(self, pergunta, resposta):
        self.motor_perguntas.adicionar_seed(pergunta, resposta)
        self.auditoria.perguntas_respostas[pergunta.lower()] = resposta

    # Processamento de perguntas
    def processar_pergunta(self, pergunta):
        resposta_motor = self.motor_perguntas.gerar_resposta(pergunta)
        if resposta_motor.startswith("Preciso de mais detalhes"):
            return self.adaptador.responder_pergunta(pergunta)
        else:
            return resposta_motor

    # Verificação de parâmetros críticos
    def verificar_valores_criticos(self, parametro, valor):
        return self.auditoria.verificar_parametro(parametro, valor)

    # Logs
    def registrar_log(self, mensagem):
        self.auditoria.registrar_log(mensagem)

# ============================================================
# EXEMPLO DE USO
# ============================================================
if __name__ == "__main__":
    nucleo = NucleoFinal()

    # Seeds iniciais
    nucleo.adicionar_seed_pergunta(
        "qual é o status do modulo financeiro?",
        "O módulo financeiro está operando dentro dos parâmetros previstos."
    )
    nucleo.adicionar_seed_pergunta(
        "tem algum risco de falso positivo?",
        "Todos os parâmetros foram verificados e não há indícios de falsos positivos."
    )

    # Documento de auditoria
    nucleo.adicionar_documento("doc001", {"tipo": "relatório", "conteudo": "Auditoria interna completa."})

    # Teste de perguntas
    print(nucleo.processar_pergunta("Qual é o status do modulo financeiro?"))
    print(nucleo.processar_pergunta("Existe risco de erro no módulo financeiro?"))