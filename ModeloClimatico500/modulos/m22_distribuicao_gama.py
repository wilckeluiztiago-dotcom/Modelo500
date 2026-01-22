# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 22
Distribuição Gamma para precipitação
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Tuple


class ModeloGammaPrecipitacao:
    """Modelo de distribuição Gamma para precipitação diária."""
    
    def __init__(self):
        self.forma = None  # α (shape)
        self.escala = None  # β (scale)
        self.prob_chuva = None
    
    def ajustar(self, precipitacao: np.ndarray, limiar: float = 0.1) -> Dict:
        """Ajusta modelo Gamma misto (zeros + Gamma)."""
        dias_chuva = precipitacao > limiar
        self.prob_chuva = np.mean(dias_chuva)
        
        precip_positiva = precipitacao[dias_chuva]
        if len(precip_positiva) > 1:
            self.forma, _, self.escala = stats.gamma.fit(precip_positiva, floc=0)
        else:
            self.forma, self.escala = 2, np.mean(precipitacao[precipitacao > 0]) / 2
        
        return {
            'prob_chuva': self.prob_chuva,
            'forma': self.forma,
            'escala': self.escala,
            'media_gamma': self.forma * self.escala
        }
    
    def simular(self, n_dias: int) -> np.ndarray:
        """Simula precipitação diária."""
        precipitacao = np.zeros(n_dias)
        dias_chuva = np.random.random(n_dias) < self.prob_chuva
        n_chuva = np.sum(dias_chuva)
        
        if n_chuva > 0:
            precipitacao[dias_chuva] = stats.gamma.rvs(
                self.forma, scale=self.escala, size=n_chuva
            )
        
        return precipitacao
    
    def calcular_quantil(self, p: float) -> float:
        """Calcula quantil da precipitação positiva."""
        return stats.gamma.ppf(p, self.forma, scale=self.escala)
    
    def probabilidade_exceder(self, valor: float) -> float:
        """P(Precipitação > valor | dia com chuva)."""
        return 1 - stats.gamma.cdf(valor, self.forma, scale=self.escala)


def ajustar_gamma_por_mes(df: pd.DataFrame, col_precip: str = 'precipitacao', col_data: str = 'data') -> Dict:
    """Ajusta modelo Gamma para cada mês."""
    df = df.copy()
    df[col_data] = pd.to_datetime(df[col_data])
    df['mes'] = df[col_data].dt.month
    
    modelos_mes = {}
    for mes in range(1, 13):
        dados_mes = df[df['mes'] == mes][col_precip].values
        modelo = ModeloGammaPrecipitacao()
        params = modelo.ajustar(dados_mes)
        modelos_mes[mes] = {'modelo': modelo, 'parametros': params}
    
    return modelos_mes


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(2, 10, 365)
    precip[np.random.random(365) < 0.4] = 0
    
    modelo = ModeloGammaPrecipitacao()
    params = modelo.ajustar(precip)
    print(f"Parâmetros: {params}")
    print(f"P(precip > 50mm | chuva): {modelo.probabilidade_exceder(50):.3f}")
