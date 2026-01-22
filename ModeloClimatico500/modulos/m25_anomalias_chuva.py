# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 25: Detecção de anomalias de precipitação. Autor: Luiz Tiago Wilcke"""

import numpy as np
import pandas as pd
from typing import Dict, List


class DetectorAnomalias:
    """Detecta anomalias de precipitação usando múltiplos métodos."""
    
    def __init__(self, janela_referencia: int = 30):
        self.janela = janela_referencia
        self.climatologia: Dict = {}
    
    def calcular_climatologia(self, df: pd.DataFrame, col_data: str = 'data', col_valor: str = 'precipitacao') -> pd.DataFrame:
        """Calcula climatologia mensal."""
        df = df.copy()
        df[col_data] = pd.to_datetime(df[col_data])
        df['mes'] = df[col_data].dt.month
        
        clim = df.groupby('mes')[col_valor].agg(['mean', 'std']).reset_index()
        clim.columns = ['mes', 'media_climatologica', 'desvio_climatologico']
        self.climatologia = clim.set_index('mes').to_dict('index')
        return clim
    
    def detectar_anomalias_zscore(self, df: pd.DataFrame, limiar: float = 2.0) -> pd.DataFrame:
        """Detecta anomalias usando Z-score."""
        df = df.copy()
        df['mes'] = pd.to_datetime(df['data']).dt.month
        
        anomalias = []
        for _, row in df.iterrows():
            if row['mes'] in self.climatologia:
                media = self.climatologia[row['mes']]['media_climatologica']
                desvio = self.climatologia[row['mes']]['desvio_climatologico']
                zscore = (row['precipitacao'] - media) / desvio if desvio > 0 else 0
                anomalias.append({
                    'data': row['data'], 'zscore': zscore,
                    'anomalia': abs(zscore) > limiar,
                    'tipo': 'excesso' if zscore > limiar else ('deficit' if zscore < -limiar else 'normal')
                })
        return pd.DataFrame(anomalias)
    
    def calcular_percentil_historico(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calcula percentil de cada observação."""
        df = df.copy()
        df['mes'] = pd.to_datetime(df['data']).dt.month
        
        for mes in df['mes'].unique():
            mask = df['mes'] == mes
            valores_mes = df.loc[mask, 'precipitacao']
            df.loc[mask, 'percentil'] = valores_mes.rank(pct=True) * 100
        
        return df


if __name__ == "__main__":
    np.random.seed(42)
    datas = pd.date_range('2020-01-01', periods=365)
    df = pd.DataFrame({'data': datas, 'precipitacao': np.random.gamma(2, 15, 365)})
    
    detector = DetectorAnomalias()
    detector.calcular_climatologia(df)
    anomalias = detector.detectar_anomalias_zscore(df)
    print(f"Anomalias detectadas: {anomalias['anomalia'].sum()}")
