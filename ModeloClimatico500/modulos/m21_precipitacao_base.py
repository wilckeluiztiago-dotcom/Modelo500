# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 21
Classes base para modelagem de precipitação
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
from typing import Dict, Optional, Tuple
from scipy import stats


class ModeloPrecipitacaoBase(ABC):
    """Classe abstrata base para modelos de precipitação."""
    
    def __init__(self, nome: str):
        self.nome = nome
        self.parametros: Dict = {}
        self.ajustado = False
    
    @abstractmethod
    def ajustar(self, dados: np.ndarray) -> None:
        """Ajusta o modelo aos dados."""
        pass
    
    @abstractmethod
    def simular(self, n: int) -> np.ndarray:
        """Simula precipitação."""
        pass
    
    def calcular_probabilidade(self, valor: float) -> float:
        """Calcula P(X <= valor)."""
        raise NotImplementedError


class DistribuicaoGamma(ModeloPrecipitacaoBase):
    """Distribuição Gamma para dias com chuva."""
    
    def __init__(self):
        super().__init__("Gamma")
        self.forma = None  # k (shape)
        self.escala = None  # θ (scale)
    
    def ajustar(self, dados: np.ndarray) -> None:
        """Ajusta distribuição Gamma aos dados positivos."""
        dados_positivos = dados[dados > 0]
        if len(dados_positivos) < 2:
            raise ValueError("Dados insuficientes")
        
        self.forma, loc, self.escala = stats.gamma.fit(dados_positivos, floc=0)
        self.parametros = {'forma': self.forma, 'escala': self.escala}
        self.ajustado = True
    
    def simular(self, n: int) -> np.ndarray:
        """Simula precipitação usando Gamma."""
        if not self.ajustado:
            raise ValueError("Modelo não ajustado")
        return stats.gamma.rvs(self.forma, scale=self.escala, size=n)
    
    def calcular_probabilidade(self, valor: float) -> float:
        """Calcula CDF."""
        return stats.gamma.cdf(valor, self.forma, scale=self.escala)


class ModeloOcorrenciaChuva:
    """Modelo para ocorrência de dias com/sem chuva."""
    
    def __init__(self, limiar_chuva: float = 0.1):
        self.limiar = limiar_chuva
        self.prob_chuva = None
        self.prob_seco_dado_seco = None
        self.prob_chuva_dado_chuva = None
    
    def ajustar(self, precipitacao: np.ndarray) -> None:
        """Ajusta modelo de ocorrência."""
        dia_chuva = precipitacao > self.limiar
        n = len(dia_chuva)
        
        self.prob_chuva = np.mean(dia_chuva)
        
        # Probabilidades de transição
        n_ss, n_sc, n_cs, n_cc = 0, 0, 0, 0
        for i in range(1, n):
            if not dia_chuva[i-1] and not dia_chuva[i]:
                n_ss += 1
            elif not dia_chuva[i-1] and dia_chuva[i]:
                n_sc += 1
            elif dia_chuva[i-1] and not dia_chuva[i]:
                n_cs += 1
            else:
                n_cc += 1
        
        self.prob_seco_dado_seco = n_ss / (n_ss + n_sc) if (n_ss + n_sc) > 0 else 0.5
        self.prob_chuva_dado_chuva = n_cc / (n_cc + n_cs) if (n_cc + n_cs) > 0 else 0.5
    
    def simular_ocorrencia(self, n: int, estado_inicial: bool = False) -> np.ndarray:
        """Simula sequência de dias secos/úmidos."""
        estados = np.zeros(n, dtype=bool)
        estados[0] = estado_inicial
        
        for i in range(1, n):
            if estados[i-1]:
                estados[i] = np.random.random() < self.prob_chuva_dado_chuva
            else:
                estados[i] = np.random.random() < (1 - self.prob_seco_dado_seco)
        
        return estados


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(2, 10, 365)
    precip[np.random.random(365) < 0.3] = 0
    
    gamma = DistribuicaoGamma()
    gamma.ajustar(precip)
    print(f"Gamma params: {gamma.parametros}")
    
    ocorrencia = ModeloOcorrenciaChuva()
    ocorrencia.ajustar(precip)
    print(f"P(chuva): {ocorrencia.prob_chuva:.3f}")
