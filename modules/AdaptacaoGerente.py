# ============================================================
# MÓDULO: AdaptacaoGerente
# Objetivo: Garantir respostas coerentes independentemente
#           do perfil ou nível técnico do interlocutor
# ============================================================

class AdaptacaoGerente:
    def __init__(self, auditoria_module):
        self.auditoria = auditoria_module
        self.perfil_interlocutor = None  # 'basico', 'intermediario', 'avancado'

    def avaliar_perfil(self, pergunta):
        # Avaliação simples do nível do interlocutor
        termos_tecnicos = ['modulo', 'compliance', 'rastreamento', 'parametro']
        count = sum(1 for termo in termos_tecnicos if termo in pergunta.lower())
        if count >= 3:
            self.perfil_interlocutor = 'avancado'
        elif count == 1 or count == 2:
            self.perfil_interlocutor = 'intermediario'
        else:
            self.perfil_interlocutor = 'basico'

    def responder_pergunta(self, pergunta):
        self.avaliar_perfil(pergunta)
        resposta = self.auditoria.responder(pergunta)

        # Escalonamento de resposta
        if self.perfil_interlocutor == 'basico':
            return f"Explicando de forma simplificada: {resposta}"
        elif self.perfil_interlocutor == 'intermediario':
            return f"Explicação intermediária: {resposta}"
        else:  # avançado
            return f"Resposta técnica completa: {resposta}"