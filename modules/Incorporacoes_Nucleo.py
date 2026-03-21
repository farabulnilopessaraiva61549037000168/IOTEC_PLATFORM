# ===============================================================
# Módulo: Incorporacoes_Nucleo
# Autor: Sistema de Inteligência Interna
# Objetivo: Transformar premissas econômicas, financeiras e operacionais
#           em decisões automatizadas dentro do núcleo.
#           Cria instinto técnico, pondera riscos, oportunidades e liberações.
# Data: 2026-03-03
# ===============================================================

from typing import Dict, Any
import math
import datetime

# ---------------------------------------------------------------
# Classe principal do módulo de incorporações
# ---------------------------------------------------------------
class IncorporacoesNucleo:
    """
    Classe responsável por gerenciar as incorporações, calculando decisões
    baseadas em fatores econômicos, financeiros e operacionais.
    Inclui histórico de decisões, análise de risco e ponderações técnicas.
    """

    def __init__(self):
        # Histórico de decisões
        self.historico_decisoes = []
        # Configurações de pesos para cálculo de risco
        self.pesos = {
            'risco_pais': 0.3,
            'taxa_juros': 0.2,
            'cambio': 0.2,
            'custo_capital': 0.3
        }

    # -----------------------------------------------------------
    # Função: calcular_risco
    # Entrada: dicionário de fatores econômicos
    # Saída: índice de risco entre 0 e 1
    # -----------------------------------------------------------
    def calcular_risco(self, fatores: Dict[str, float]) -> float:
        """
        Calcula o risco ponderado com base nos fatores fornecidos.
        """
        risco_total = 0.0
        for fator, peso in self.pesos.items():
            valor = fatores.get(fator, 0)
            risco_total += valor * peso
        # Garantir que o risco não ultrapasse 1
        risco_total = min(risco_total, 1.0)
        return risco_total

    # -----------------------------------------------------------
    # Função: avaliar_oportunidade
    # Entrada: risco (0-1), retorno_estimado
    # Saída: decisão "liberar" ou "bloquear"
    # -----------------------------------------------------------
    def avaliar_oportunidade(self, risco: float, retorno_estimado: float) -> str:
        """
        Avalia se a oportunidade deve ser liberada ou bloqueada
        com base no risco e retorno esperado.
        """
        decisao = "bloquear"
        # Se o risco for baixo e retorno razoável, liberar
        if risco < 0.5 and retorno_estimado > 0.05:
            decisao = "liberar"

        # Registrar no histórico
        self.historico_decisoes.append({
            'data': datetime.datetime.now(),
            'risco': risco,
            'retorno_estimado': retorno_estimado,
            'decisao': decisao
        })
        return decisao

    # -----------------------------------------------------------
    # Função: obter_historico
    # Saída: lista de decisões anteriores
    # -----------------------------------------------------------
    def obter_historico(self) -> list:
        return self.historico_decisoes

    # -----------------------------------------------------------
    # Função: atualizar_pesos
    # Entrada: novos pesos
    # -----------------------------------------------------------
    def atualizar_pesos(self, novos_pesos: Dict[str, float]):
        """
        Atualiza os pesos usados no cálculo de risco.
        """
        for chave, valor in novos_pesos.items():
            if chave in self.pesos:
                self.pesos[chave] = valor

# ---------------------------------------------------------------
# Exemplo de uso do módulo
# ---------------------------------------------------------------
if __name__ == "__main__":
    nucleo = IncorporacoesNucleo()

    fatores_exemplo = {
        'risco_pais': 0.4,
        'taxa_juros': 0.1,
        'cambio': 0.05,
        'custo_capital': 0.2
    }

    risco = nucleo.calcular_risco(fatores_exemplo)
    decisao = nucleo.avaliar_oportunidade(risco, retorno_estimado=0.1)

    print("Risco calculado:", risco)
    print("Decisão do núcleo:", decisao)
    print("Histórico:", nucleo.obter_historico())