# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 23
Cadeia de Markov para precipitação
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple


class CadeiaMarkovPrecipitacao:
    """Cadeia de Markov para transição seco/úmido."""
    
    def __init__(self, limiar_chuva: float = 0.1):
        self.limiar = limiar_chuva
        self.matriz_transicao = None  # P = [[p00, p01], [p10, p11]]
        self.estados = ['seco', 'umido']
    
    def ajustar(self, precipitacao: np.ndarray) -> Dict:
        """Estima matriz de transição."""
        dias_chuva = precipitacao > self.limiar
        
        contagem = np.zeros((2, 2))
        for i in range(1, len(dias_chuva)):
            estado_anterior = int(dias_chuva[i-1])
            estado_atual = int(dias_chuva[i])
            contagem[estado_anterior, estado_atual] += 1
        
        # Normalizar
        self.matriz_transicao = contagem / contagem.sum(axis=1, keepdims=True)
        
        return {
            'p_seco_seco': self.matriz_transicao[0, 0],
            'p_seco_umido': self.matriz_transicao[0, 1],
            'p_umido_seco': self.matriz_transicao[1, 0],
            'p_umido_umido': self.matriz_transicao[1, 1]
        }
    
    def distribuicao_estacionaria(self) -> Dict:
        """Calcula distribuição estacionária."""
        p01 = self.matriz_transicao[0, 1]
        p10 = self.matriz_transicao[1, 0]
        
        pi_umido = p01 / (p01 + p10)
        pi_seco = 1 - pi_umido
        
        return {'pi_seco': pi_seco, 'pi_umido': pi_umido}
    
    def simular(self, n_dias: int, estado_inicial: int = 0) -> np.ndarray:
        """Simula sequência de estados."""
        estados = np.zeros(n_dias, dtype=int)
        estados[0] = estado_inicial
        
        for i in range(1, n_dias):
            p_transicao = self.matriz_transicao[estados[i-1], 1]
            estados[i] = 1 if np.random.random() < p_transicao else 0
        
        return estados
    
    def duracao_media_periodos(self) -> Dict:
        """Calcula duração média de períodos secos e úmidos."""
        return {
            'duracao_seca': 1 / self.matriz_transicao[0, 1],
            'duracao_umida': 1 / self.matriz_transicao[1, 0]
        }


class CadeiaMarkovOrdemSuperior:
    """Cadeia de Markov de ordem 2 para precipitação."""
    
    def __init__(self, limiar: float = 0.1):
        self.limiar = limiar
        self.matriz_transicao = None  # 4x2: (00,01,10,11) -> (0,1)
    
    def ajustar(self, precipitacao: np.ndarray) -> Dict:
        """Estima probabilidades condicionais de ordem 2."""
        dias_chuva = precipitacao > self.limiar
        
        contagem = np.zeros((4, 2))
        for i in range(2, len(dias_chuva)):
            estado_2 = int(dias_chuva[i-2])
            estado_1 = int(dias_chuva[i-1])
            estado_0 = int(dias_chuva[i])
            idx_anterior = estado_2 * 2 + estado_1
            contagem[idx_anterior, estado_0] += 1
        
        self.matriz_transicao = contagem / contagem.sum(axis=1, keepdims=True)
        
        return {'matriz': self.matriz_transicao.tolist()}


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(2, 10, 365)
    precip[np.random.random(365) < 0.4] = 0
    
    markov = CadeiaMarkovPrecipitacao()
    params = markov.ajustar(precip)
    print(f"Matriz de transição: {params}")
    print(f"Distribuição estacionária: {markov.distribuicao_estacionaria()}")
    print(f"Duração média: {markov.duracao_media_periodos()}")
