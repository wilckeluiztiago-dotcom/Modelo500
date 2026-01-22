# -*- coding: utf-8 -*-
"""Módulos 36-42: Temperatura e crescimento. Autor: Luiz Tiago Wilcke"""

import numpy as np
import pandas as pd
from typing import Dict


# m36_temperatura_base.py
class ModeloTemperaturaBase:
    """Classes base para temperatura."""
    
    def calcular_media_movel(self, temperatura: np.ndarray, janela: int = 30) -> np.ndarray:
        return pd.Series(temperatura).rolling(janela, center=True).mean().values


# m37_tendencia_termica.py
class AnalisadorTendenciaTermica:
    """Análise de tendência de aquecimento."""
    
    def calcular_tendencia(self, temperatura: np.ndarray, anos: np.ndarray) -> Dict:
        from scipy import stats
        slope, intercept, r, p, se = stats.linregress(anos, temperatura)
        return {
            'tendencia_por_decada': slope * 10,
            'r_quadrado': r**2,
            'p_valor': p,
            'significativo': p < 0.05
        }


# m38_ondas_calor.py
class DetectorOndasCalor:
    """Detecta ondas de calor."""
    
    def detectar(self, temperatura: np.ndarray, limiar_percentil: float = 90, duracao_min: int = 3) -> list:
        limiar = np.percentile(temperatura, limiar_percentil)
        ondas = []
        acima = temperatura > limiar
        
        inicio = None
        for i, val in enumerate(acima):
            if val and inicio is None:
                inicio = i
            elif not val and inicio is not None:
                if i - inicio >= duracao_min:
                    ondas.append({'inicio': inicio, 'fim': i-1, 'duracao': i - inicio})
                inicio = None
        return ondas


# m39_graus_dia.py
class CalculadorGrausDia:
    """Calcula graus-dia de aquecimento e resfriamento."""
    
    def graus_dia_aquecimento(self, temp: np.ndarray, base: float = 18.0) -> np.ndarray:
        return np.maximum(0, base - temp)
    
    def graus_dia_resfriamento(self, temp: np.ndarray, base: float = 25.0) -> np.ndarray:
        return np.maximum(0, temp - base)


# m40_crescimento_vegetacao.py
class ModeloNDVI:
    """Modelo de crescimento de vegetação (NDVI)."""
    
    def calcular_anomalia_ndvi(self, ndvi: np.ndarray) -> np.ndarray:
        media = np.mean(ndvi)
        return ndvi - media
    
    def correlacao_precipitacao(self, ndvi: np.ndarray, precipitacao: np.ndarray, lag: int = 1) -> float:
        if lag > 0:
            return np.corrcoef(ndvi[lag:], precipitacao[:-lag])[0, 1]
        return np.corrcoef(ndvi, precipitacao)[0, 1]


# m41_evapotranspiracao.py
class CalculadorEvapotranspiracao:
    """Calcula evapotranspiração potencial (Thornthwaite)."""
    
    def thornthwaite(self, temperatura_media: np.ndarray, latitude: float = -15) -> np.ndarray:
        # Índice de calor anual
        I = np.sum(np.maximum(0, temperatura_media / 5) ** 1.514)
        a = 6.75e-7 * I**3 - 7.71e-5 * I**2 + 1.79e-2 * I + 0.49
        
        etp = 16 * (10 * np.maximum(0, temperatura_media) / I) ** a
        return etp


# m42_balanco_hidrico.py
class ModeloBalancoHidrico:
    """Modelo de balanço hídrico regional."""
    
    def __init__(self, cap_campo: float = 100):
        self.cap_campo = cap_campo
    
    def calcular_balanco(self, precipitacao: np.ndarray, etp: np.ndarray) -> Dict:
        n = len(precipitacao)
        arm = np.zeros(n)
        etr = np.zeros(n)
        deficit = np.zeros(n)
        excedente = np.zeros(n)
        
        arm[0] = self.cap_campo / 2
        
        for i in range(n):
            p_etp = precipitacao[i] - etp[i]
            if p_etp >= 0:
                arm[i] = min(arm[i-1] + p_etp, self.cap_campo) if i > 0 else min(arm[0] + p_etp, self.cap_campo)
                etr[i] = etp[i]
                excedente[i] = max(0, arm[i-1] + p_etp - self.cap_campo) if i > 0 else 0
            else:
                arm_anterior = arm[i-1] if i > 0 else arm[0]
                arm[i] = arm_anterior * np.exp(p_etp / self.cap_campo)
                etr[i] = precipitacao[i] + (arm_anterior - arm[i])
                deficit[i] = etp[i] - etr[i]
        
        return {'armazenamento': arm, 'etr': etr, 'deficit': deficit, 'excedente': excedente}


if __name__ == "__main__":
    np.random.seed(42)
    temp = 25 + 5 * np.sin(np.linspace(0, 4*np.pi, 120)) + np.random.normal(0, 2, 120)
    
    tendencia = AnalisadorTendenciaTermica()
    anos = np.linspace(2000, 2010, 120)
    print(tendencia.calcular_tendencia(temp, anos))
