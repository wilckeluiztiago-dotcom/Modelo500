# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 27: Efeitos El Niño/La Niña. Autor: Luiz Tiago Wilcke"""

import numpy as np
import pandas as pd
from typing import Dict, List


class ModeloENSO:
    """Modela efeitos do El Niño e La Niña no clima brasileiro."""
    
    # Impacto por região (multiplicador de precipitação)
    IMPACTO_EL_NINO = {
        'Norte': 0.85, 'Nordeste': 0.70, 'Centro-Oeste': 0.95,
        'Sudeste': 1.10, 'Sul': 1.40
    }
    IMPACTO_LA_NINA = {
        'Norte': 1.15, 'Nordeste': 1.20, 'Centro-Oeste': 1.05,
        'Sudeste': 0.95, 'Sul': 0.70
    }
    
    def __init__(self):
        self.oni_historico: pd.DataFrame = None
    
    def gerar_oni_sintetico(self, n_meses: int = 300) -> pd.DataFrame:
        """Gera índice ONI sintético."""
        # Autocorrelação típica de ENSO
        oni = np.zeros(n_meses)
        for i in range(1, n_meses):
            oni[i] = 0.9 * oni[i-1] + np.random.normal(0, 0.4)
        
        datas = pd.date_range(start='2000-01-01', periods=n_meses, freq='MS')
        self.oni_historico = pd.DataFrame({'data': datas, 'oni': oni})
        return self.oni_historico
    
    def classificar_fase_enso(self, oni: float) -> str:
        """Classifica fase ENSO baseado no ONI."""
        if oni >= 0.5:
            return 'El Niño'
        elif oni <= -0.5:
            return 'La Niña'
        return 'Neutro'
    
    def calcular_fator_precipitacao(self, oni: float, regiao: str) -> float:
        """Calcula fator multiplicador para precipitação."""
        if oni >= 0.5:
            fator_base = self.IMPACTO_EL_NINO.get(regiao, 1.0)
            intensidade = min((oni - 0.5) / 2.0, 1.0)
        elif oni <= -0.5:
            fator_base = self.IMPACTO_LA_NINA.get(regiao, 1.0)
            intensidade = min((-oni - 0.5) / 2.0, 1.0)
        else:
            return 1.0
        return 1.0 + (fator_base - 1.0) * intensidade
    
    def ajustar_precipitacao(self, precipitacao: np.ndarray, oni: np.ndarray, regiao: str) -> np.ndarray:
        """Ajusta precipitação pelo efeito ENSO."""
        fatores = np.array([self.calcular_fator_precipitacao(o, regiao) for o in oni])
        return precipitacao * fatores


if __name__ == "__main__":
    np.random.seed(42)
    modelo = ModeloENSO()
    oni_df = modelo.gerar_oni_sintetico(120)
    
    precip = np.random.gamma(5, 20, 120)
    precip_ajustada = modelo.ajustar_precipitacao(precip, oni_df['oni'].values, 'Sul')
    
    print(f"Precipitação média original: {precip.mean():.1f}mm")
    print(f"Precipitação média ajustada: {precip_ajustada.mean():.1f}mm")
