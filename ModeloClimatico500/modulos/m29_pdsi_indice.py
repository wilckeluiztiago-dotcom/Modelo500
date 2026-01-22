# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 29: Índice PDSI. Autor: Luiz Tiago Wilcke"""

import numpy as np
import pandas as pd
from typing import Dict


class CalculadorPDSI:
    """Índice de Severidade de Seca de Palmer (PDSI)."""
    
    CLASSIFICACAO = {
        (4.0, np.inf): 'Extremamente úmido', (3.0, 4.0): 'Muito úmido',
        (2.0, 3.0): 'Moderadamente úmido', (-2.0, 2.0): 'Normal',
        (-3.0, -2.0): 'Seca moderada', (-4.0, -3.0): 'Seca severa',
        (-np.inf, -4.0): 'Seca extrema'
    }
    
    def __init__(self, awc: float = 100):
        self.awc = awc  # Capacidade de armazenamento de água
    
    def calcular_pdsi(self, precipitacao: np.ndarray, etp: np.ndarray, temperatura: np.ndarray = None) -> np.ndarray:
        """Calcula PDSI simplificado."""
        n = len(precipitacao)
        pdsi = np.zeros(n)
        
        # Balanço hídrico simplificado
        armazenamento = self.awc / 2
        for i in range(n):
            p = precipitacao[i]
            et = etp[i] if etp is not None else 5 * (temperatura[i] if temperatura is not None else 20) / 25
            
            entrada = armazenamento + p
            saida = min(entrada, et)
            armazenamento = min(entrada - saida, self.awc)
            
            deficit = max(0, et - entrada + armazenamento)
            excesso = max(0, entrada - et - self.awc)
            
            d_valor = (p - et) / 25
            if i > 0:
                pdsi[i] = 0.897 * pdsi[i-1] + d_valor
            else:
                pdsi[i] = d_valor
        
        return np.clip(pdsi, -6, 6)


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(3, 15, 120)
    etp = np.random.uniform(80, 120, 120)
    
    calc = CalculadorPDSI()
    pdsi = calc.calcular_pdsi(precip, etp)
    print(f"PDSI médio: {pdsi.mean():.2f}")
