# -*- coding: utf-8 -*-
"""Módulos 31-35: Seca e análises. Autor: Luiz Tiago Wilcke"""

# m31_duracao_seca.py
import numpy as np
import pandas as pd


class AnalisadorDuracaoSeca:
    """Analisa duração e severidade de secas."""
    
    def analisar_duracao(self, indice: np.ndarray, limiar: float = -1.0) -> dict:
        duracoes = []
        duracao_atual = 0
        for val in indice:
            if val < limiar:
                duracao_atual += 1
            elif duracao_atual > 0:
                duracoes.append(duracao_atual)
                duracao_atual = 0
        if duracao_atual > 0:
            duracoes.append(duracao_atual)
        
        return {
            'num_secas': len(duracoes),
            'duracao_media': np.mean(duracoes) if duracoes else 0,
            'duracao_max': np.max(duracoes) if duracoes else 0
        }


# m32_deficit_hidrico.py
class CalculadorDeficitHidrico:
    """Calcula déficit hídrico regional."""
    
    def calcular_deficit(self, precipitacao: np.ndarray, evapotranspiracao: np.ndarray) -> np.ndarray:
        return np.maximum(0, evapotranspiracao - precipitacao)
    
    def deficit_acumulado(self, precipitacao: np.ndarray, evapotranspiracao: np.ndarray) -> np.ndarray:
        deficit = self.calcular_deficit(precipitacao, evapotranspiracao)
        return np.cumsum(deficit)


# m33_probabilidade_seca.py
from scipy import stats

class ModeloProbabilidadeSeca:
    """Modela probabilidade de ocorrência de secas."""
    
    def estimar_probabilidade(self, indice: np.ndarray, limiar: float = -1.0) -> float:
        abaixo = np.sum(indice < limiar)
        return abaixo / len(indice)
    
    def tempo_retorno(self, probabilidade: float) -> float:
        if probabilidade <= 0:
            return np.inf
        return 1.0 / probabilidade


# m34_vulnerabilidade.py
class AvaliadorVulnerabilidade:
    """Avalia vulnerabilidade à seca por estado."""
    
    PESOS = {'frequencia_seca': 0.3, 'duracao_media': 0.3, 'intensidade': 0.2, 'recursos_hidricos': 0.2}
    
    def calcular_indice_vulnerabilidade(self, metricas: dict) -> float:
        score = 0
        for metrica, peso in self.PESOS.items():
            if metrica in metricas:
                score += metricas[metrica] * peso
        return score


# m35_impacto_agricola.py
class ModeloImpactoAgricola:
    """Modelo de impacto de seca na agricultura."""
    
    def estimar_perda_producao(self, indice_seca: float, cultura: str = 'geral') -> float:
        sensibilidade = {'soja': 1.2, 'milho': 1.0, 'cafe': 0.8, 'cana': 0.6, 'geral': 1.0}
        fator = sensibilidade.get(cultura, 1.0)
        
        if indice_seca >= 0:
            return 0
        perda = min(1.0, abs(indice_seca) * 0.15 * fator)
        return perda * 100  # Percentual


if __name__ == "__main__":
    np.random.seed(42)
    indice = np.random.normal(0, 1.2, 120)
    
    analisador = AnalisadorDuracaoSeca()
    print(analisador.analisar_duracao(indice))
    
    modelo_prob = ModeloProbabilidadeSeca()
    print(f"P(seca): {modelo_prob.estimar_probabilidade(indice):.2%}")
