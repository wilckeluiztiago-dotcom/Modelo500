# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 08
Agregação temporal de dados
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, List


class AgregadorTemporal:
    """Agrega dados em diferentes escalas temporais."""
    
    def agregar_diario_para_mensal(self, df: pd.DataFrame, coluna_data: str = 'data') -> pd.DataFrame:
        """Agrega dados diários para mensais."""
        df = df.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        df['ano_mes'] = df[coluna_data].dt.to_period('M')
        
        colunas_num = df.select_dtypes(include=[np.number]).columns
        agregacoes = {col: ['mean', 'min', 'max', 'std'] for col in colunas_num}
        
        df_mensal = df.groupby('ano_mes').agg(agregacoes)
        df_mensal.columns = ['_'.join(col) for col in df_mensal.columns]
        return df_mensal.reset_index()
    
    def agregar_mensal_para_anual(self, df: pd.DataFrame, coluna_data: str = 'data') -> pd.DataFrame:
        """Agrega dados mensais para anuais."""
        df = df.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        df['ano'] = df[coluna_data].dt.year
        
        colunas_num = df.select_dtypes(include=[np.number]).columns
        return df.groupby('ano')[colunas_num].agg(['mean', 'sum', 'min', 'max']).reset_index()
    
    def calcular_climatologia_mensal(self, df: pd.DataFrame, coluna_data: str = 'data', coluna_valor: str = 'valor') -> pd.DataFrame:
        """Calcula climatologia mensal (média de longo prazo por mês)."""
        df = df.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        df['mes'] = df[coluna_data].dt.month
        
        climatologia = df.groupby('mes')[coluna_valor].agg(['mean', 'std', 'min', 'max'])
        climatologia.columns = ['media_climatologica', 'desvio_climatologico', 'minimo_historico', 'maximo_historico']
        return climatologia.reset_index()
    
    def calcular_anomalias(self, df: pd.DataFrame, coluna_data: str = 'data', coluna_valor: str = 'valor') -> pd.DataFrame:
        """Calcula anomalias em relação à climatologia."""
        df = df.copy()
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        df['mes'] = df[coluna_data].dt.month
        
        climatologia = self.calcular_climatologia_mensal(df, coluna_data, coluna_valor)
        df = df.merge(climatologia[['mes', 'media_climatologica', 'desvio_climatologico']], on='mes')
        
        df['anomalia'] = df[coluna_valor] - df['media_climatologica']
        df['anomalia_padronizada'] = df['anomalia'] / df['desvio_climatologico']
        
        return df


if __name__ == "__main__":
    np.random.seed(42)
    datas = pd.date_range('2020-01-01', periods=365, freq='D')
    df_teste = pd.DataFrame({'data': datas, 'temperatura': np.random.normal(25, 5, 365)})
    
    agregador = AgregadorTemporal()
    df_mensal = agregador.agregar_diario_para_mensal(df_teste)
    print(df_mensal.head())
