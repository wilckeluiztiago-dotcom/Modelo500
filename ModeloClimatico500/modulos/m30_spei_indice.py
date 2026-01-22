# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 30: Índice SPEI. Autor: Luiz Tiago Wilcke"""

import numpy as np
from scipy import stats


class CalculadorSPEI:
    """Índice Padronizado de Precipitação-Evapotranspiração."""
    
    def __init__(self, escala: int = 3):
        self.escala = escala
    
    def calcular_spei(self, precipitacao: np.ndarray, etp: np.ndarray) -> np.ndarray:
        """SPEI = P - ETP normalizado."""
        balanco = precipitacao - etp
        
        # Acumular na escala
        if self.escala > 1:
            balanco_acum = np.convolve(balanco, np.ones(self.escala), mode='valid')
        else:
            balanco_acum = balanco
        
        # Ajustar log-logística e transformar para normal
        spei = np.full(len(precipitacao), np.nan)
        
        # Usar z-score como aproximação
        media = np.nanmean(balanco_acum)
        desvio = np.nanstd(balanco_acum)
        if desvio > 0:
            spei_vals = (balanco_acum - media) / desvio
            spei[self.escala-1:self.escala-1+len(spei_vals)] = np.clip(spei_vals, -3.5, 3.5)
        
        return spei


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(3, 20, 120)
    etp = np.random.uniform(80, 120, 120)
    
    calc = CalculadorSPEI(escala=3)
    spei = calc.calcular_spei(precip, etp)
    print(f"SPEI médio: {np.nanmean(spei):.3f}")
