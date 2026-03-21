# ============================================================
# NÚCLEO DE AUDITORIA AVANÇADO – VERSÃO ULTRA/SUPER
# Objetivo: Auditoria técnica completa, adaptação de interlocutor,
#           prevenção de falsos positivos, consultas e registro total
# ============================================================

import datetime
import json
import random

# ============================================================
# MÓDULO: Auditoria
# Funções: checagem de dados, documentos, parâmetros críticos
# ============================================================
class Auditoria:
    def __init__(self):
        self.documentos = {}  # Armazena documentos e laudos
        self.logs = []        # Armazena logs de interações
        self.perguntas_respostas = {}  # Base de seeds para auditoria
        self.parametros_criticos = {}  # Parâmetros de risco e falsos positivos

    def adicionar_documento(self, id_doc, conteudo):
        self.documentos[id_doc] = conteudo
        self.registrar_log(f"Documento {id_doc} adicionado")

    def registrar_log(self, mensagem):
        timestamp = datetime.datetime.now().isoformat()
        self.logs.append({"timestamp": timestamp, "mensagem": mensagem})

    def responder(self, pergunta):
        # Busca pergunta exata ou aproximada
        pergunta_lower = pergunta.lower()
        resposta = self.perguntas_respostas.get(pergunta_lower, None)
        if resposta:
            self.registrar_log(f"Pergunta respondida: {pergunta}")
            return resposta
        else:
            self.registrar_log(f"Pergunta sem correspondência: {pergunta}")
            return "Pode me fornecer mais detalhes para análise precisa?"

    def verificar_parametro(self, parametro, valor):
        critico = self.parametros_criticos.get(parametro, None)
        if critico:
            if valor > critico['max'] or valor < critico['min']:
                self.registrar_log(f"Alerta crítico: {parametro} = {valor}")
                return False
        return True

# ============================================================
# MÓDULO: AdaptacaoInterlocutor
# Funções: Avalia perfil do gerente/auditor, escalona resposta
# ============================================================
class AdaptacaoInterlocutor:
    def __init__(self, auditoria_module):
        self.auditoria = auditoria_module
        self.perfil_interlocutor = None  # 'basico', 'intermediario', 'avancado'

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

        # Escalonamento
        if self.perfil_interlocutor == 'basico':
            return f"Explicando de forma simplificada: {resposta}"
        elif self.perfil_interlocutor == 'intermediario':
            return f"Explicação intermediária: {resposta}"
        else:  # avançado
            return f"Resposta técnica completa: {resposta}"

# ============================================================
# MÓDULO: MotorPerguntas
# Funções: Geração de seeds automáticas para auditoria e sabatina
# ============================================================
class MotorPerguntas:
    def __init__(self):
        self.seeds = {}

    def adicionar_seed(self, pergunta, resposta):
        self.seeds[pergunta.lower()] = resposta

    def gerar_resposta(self, pergunta):
        # Busca a pergunta exata ou aproximação
        pergunta_lower = pergunta.lower()
        if pergunta_lower in self.seeds:
            return self.seeds[pergunta_lower]
        else:
            # Se não existe correspondência exata, retorna aviso
            return "Preciso de mais detalhes para fornecer a resposta adequada."

# ============================================================
# MÓDULO: NúcleoUltra
# Funções: Integra auditoria, adaptação, motor de perguntas
# ============================================================
class NucleoUltra:
    def __init__(self):
        self.auditoria = Auditoria()
        self.adaptador = AdaptacaoInterlocutor(self.auditoria)
        self.motor_perguntas = MotorPerguntas()

    def adicionar_documento(self, id_doc, conteudo):
        self.auditoria.adicionar_documento(id_doc, conteudo)

    def adicionar_seed_pergunta(self, pergunta, resposta):
        self.motor_perguntas.adicionar_seed(pergunta, resposta)
        self.auditoria.perguntas_respostas[pergunta.lower()] = resposta

    def processar_pergunta(self, pergunta):
        # Primeiro tenta resposta via motor de perguntas
        resposta_motor = self.motor_perguntas.gerar_resposta(pergunta)
        if resposta_motor.startswith("Preciso de mais detalhes"):
            # Usa adaptador para fornecer resposta escalonada
            return self.adaptador.responder_pergunta(pergunta)
        else:
            return resposta_motor

    def verificar_valores_criticos(self, parametro, valor):
        return self.auditoria.verificar_parametro(parametro, valor)

    def registrar_log(self, mensagem):
        self.auditoria.registrar_log(mensagem)

# ============================================================
# EXEMPLO DE USO – Para testes e integração ao núcleo
# ============================================================
if __name__ == "__main__":
    nucleo = NucleoUltra()

    # Adicionar seeds de perguntas e respostas
    nucleo.adicionar_seed_pergunta(
        "qual é o status do modulo financeiro?",
        "O módulo financeiro está operando dentro dos parâmetros previstos."
    )
    nucleo.adicionar_seed_pergunta(
        "tem algum risco de falso positivo?",
        "Todos os parâmetros foram verificados e não há indícios de falsos positivos."
    )

    # Adicionar documento de auditoria
    nucleo.adicionar_documento("doc001", {"tipo": "relatório", "conteudo": "Auditoria interna completa."})

    # Processar perguntas simuladas
    print(nucleo.processar_pergunta("Qual é o status do modulo financeiro?"))
    print(nucleo.processar_pergunta("Existe risco de erro no módulo financeiro?"))