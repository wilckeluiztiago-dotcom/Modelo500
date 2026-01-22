# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 07
Normalização e padronização de dados
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from scipy import stats


class Normalizador:
    """Classe para normalização e padronização de dados climáticos."""
    
    def __init__(self):
        self.parametros: Dict[str, Dict] = {}
    
    def padronizar_zscore(self, serie: pd.Series) -> pd.Series:
        """Padroniza usando Z-score: Z = (X - μ) / σ"""
        media = serie.mean()
        desvio = serie.std()
        self.parametros[serie.name] = {'metodo': 'zscore', 'media': media, 'desvio': desvio}
        return (serie - media) / desvio if desvio != 0 else pd.Series(0, index=serie.index)
    
    def normalizar_minmax(self, serie: pd.Series, intervalo: Tuple = (0, 1)) -> pd.Series:
        """Normaliza para intervalo 0-1."""
        minimo, maximo = serie.min(), serie.max()
        self.parametros[serie.name] = {'metodo': 'minmax', 'minimo': minimo, 'maximo': maximo}
        if maximo == minimo:
            return pd.Series(intervalo[0], index=serie.index)
        return (serie - minimo) / (maximo - minimo) * (intervalo[1] - intervalo[0]) + intervalo[0]
    
    def padronizar_robusto(self, serie: pd.Series) -> pd.Series:
        """Padronização robusta usando mediana e IQR."""
        mediana = serie.median()
        iqr = serie.quantile(0.75) - serie.quantile(0.25)
        self.parametros[serie.name] = {'metodo': 'robusto', 'mediana': mediana, 'iqr': iqr}
        return (serie - mediana) / iqr if iqr != 0 else pd.Series(0, index=serie.index)
    
    def normalizar_dataframe(self, df: pd.DataFrame, colunas: List[str] = None, metodo: str = 'zscore') -> pd.DataFrame:
        """Normaliza múltiplas colunas de um DataFrame."""
        df_norm = df.copy()
        if colunas is None:
            colunas = df_norm.select_dtypes(include=[np.number]).columns.tolist()
        for col in colunas:
            if col in df_norm.columns:
                serie = df_norm[col].copy()
                serie.name = col
                if metodo == 'zscore':
                    df_norm[col] = self.padronizar_zscore(serie)
                elif metodo == 'minmax':
                    df_norm[col] = self.normalizar_minmax(serie)
                elif metodo == 'robusto':
                    df_norm[col] = self.padronizar_robusto(serie)
        return df_norm


if __name__ == "__main__":
    np.random.seed(42)
    df_teste = pd.DataFrame({
        'temperatura': np.random.normal(25, 5, 100),
        'precipitacao': np.abs(np.random.exponential(50, 100))
    })
    normalizador = Normalizador()
    df_norm = normalizador.normalizar_dataframe(df_teste, metodo='zscore')
    print(df_norm.describe())
