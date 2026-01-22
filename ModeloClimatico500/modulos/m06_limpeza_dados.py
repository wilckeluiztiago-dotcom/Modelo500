# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 06
Limpeza e tratamento de dados

Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Union
from scipy import stats


class LimpadorDados:
    """
    Classe para limpeza e tratamento de dados climáticos.
    
    Funcionalidades:
    - Detecção e tratamento de valores faltantes
    - Detecção e tratamento de outliers
    - Interpolação de séries temporais
    - Validação de consistência
    """
    
    def __init__(self, metodo_outlier: str = 'iqr', metodo_faltante: str = 'interpolacao'):
        """
        Inicializa o limpador.
        
        Parâmetros:
        -----------
        metodo_outlier : str
            Método para detecção de outliers ('iqr', 'zscore', 'mad')
        metodo_faltante : str
            Método para tratar valores faltantes ('interpolacao', 'media', 'mediana')
        """
        self.metodo_outlier = metodo_outlier
        self.metodo_faltante = metodo_faltante
        self.relatorio_limpeza: Dict = {}
    
    def detectar_outliers_iqr(
        self,
        serie: pd.Series,
        fator_iqr: float = 1.5
    ) -> pd.Series:
        """
        Detecta outliers usando método IQR (Interquartile Range).
        
        Outlier se: valor < Q1 - 1.5*IQR ou valor > Q3 + 1.5*IQR
        
        Parâmetros:
        -----------
        serie : pd.Series
            Série de dados para análise
        fator_iqr : float
            Fator multiplicador do IQR (padrão: 1.5)
            
        Retorna:
        --------
        pd.Series booleano indicando outliers
        """
        q1 = serie.quantile(0.25)
        q3 = serie.quantile(0.75)
        iqr = q3 - q1
        
        limite_inferior = q1 - fator_iqr * iqr
        limite_superior = q3 + fator_iqr * iqr
        
        return (serie < limite_inferior) | (serie > limite_superior)
    
    def detectar_outliers_zscore(
        self,
        serie: pd.Series,
        limiar_z: float = 3.0
    ) -> pd.Series:
        """
        Detecta outliers usando Z-score.
        
        Outlier se: |Z| > limiar
        
        Z = (x - μ) / σ
        
        Parâmetros:
        -----------
        serie : pd.Series
            Série de dados
        limiar_z : float
            Limiar do Z-score (padrão: 3.0)
            
        Retorna:
        --------
        pd.Series booleano indicando outliers
        """
        z_scores = np.abs(stats.zscore(serie.dropna()))
        outliers = pd.Series(False, index=serie.index)
        outliers.loc[serie.dropna().index] = z_scores > limiar_z
        
        return outliers
    
    def detectar_outliers_mad(
        self,
        serie: pd.Series,
        limiar: float = 3.5
    ) -> pd.Series:
        """
        Detecta outliers usando MAD (Median Absolute Deviation).
        
        Método mais robusto que Z-score para dados não-normais.
        
        MAD = mediana(|Xi - mediana(X)|)
        M = (Xi - mediana(X)) / MAD
        
        Parâmetros:
        -----------
        serie : pd.Series
            Série de dados
        limiar : float
            Limiar do M-score modificado (padrão: 3.5)
            
        Retorna:
        --------
        pd.Series booleano indicando outliers
        """
        mediana = serie.median()
        mad = np.median(np.abs(serie - mediana))
        
        if mad == 0:
            return pd.Series(False, index=serie.index)
        
        m_score = 0.6745 * (serie - mediana) / mad
        
        return np.abs(m_score) > limiar
    
    def detectar_outliers(self, serie: pd.Series) -> pd.Series:
        """Detecta outliers usando o método configurado."""
        if self.metodo_outlier == 'iqr':
            return self.detectar_outliers_iqr(serie)
        elif self.metodo_outlier == 'zscore':
            return self.detectar_outliers_zscore(serie)
        elif self.metodo_outlier == 'mad':
            return self.detectar_outliers_mad(serie)
        else:
            raise ValueError(f"Método de outlier desconhecido: {self.metodo_outlier}")
    
    def tratar_valores_faltantes(
        self,
        df: pd.DataFrame,
        colunas: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Trata valores faltantes no DataFrame.
        
        Parâmetros:
        -----------
        df : pd.DataFrame
            DataFrame com dados
        colunas : List[str], opcional
            Lista de colunas para tratar (None = todas numéricas)
            
        Retorna:
        --------
        pd.DataFrame com valores faltantes tratados
        """
        df_tratado = df.copy()
        
        if colunas is None:
            colunas = df_tratado.select_dtypes(include=[np.number]).columns.tolist()
        
        for coluna in colunas:
            if coluna not in df_tratado.columns:
                continue
            
            serie = df_tratado[coluna]
            n_faltantes = serie.isna().sum()
            
            if n_faltantes == 0:
                continue
            
            if self.metodo_faltante == 'interpolacao':
                df_tratado[coluna] = serie.interpolate(method='linear')
            elif self.metodo_faltante == 'media':
                df_tratado[coluna] = serie.fillna(serie.mean())
            elif self.metodo_faltante == 'mediana':
                df_tratado[coluna] = serie.fillna(serie.median())
            
            # Preencher valores restantes nas bordas
            df_tratado[coluna] = df_tratado[coluna].fillna(method='bfill')
            df_tratado[coluna] = df_tratado[coluna].fillna(method='ffill')
            
            self.relatorio_limpeza[f'{coluna}_faltantes'] = n_faltantes
        
        return df_tratado
    
    def tratar_outliers(
        self,
        df: pd.DataFrame,
        colunas: Optional[List[str]] = None,
        metodo_substituicao: str = 'winsorizar'
    ) -> pd.DataFrame:
        """
        Trata outliers no DataFrame.
        
        Parâmetros:
        -----------
        df : pd.DataFrame
            DataFrame com dados
        colunas : List[str], opcional
            Colunas para tratar
        metodo_substituicao : str
            Método de substituição ('winsorizar', 'remover', 'mediana')
            
        Retorna:
        --------
        pd.DataFrame com outliers tratados
        """
        df_tratado = df.copy()
        
        if colunas is None:
            colunas = df_tratado.select_dtypes(include=[np.number]).columns.tolist()
        
        for coluna in colunas:
            if coluna not in df_tratado.columns:
                continue
            
            serie = df_tratado[coluna]
            outliers = self.detectar_outliers(serie)
            n_outliers = outliers.sum()
            
            if n_outliers == 0:
                continue
            
            if metodo_substituicao == 'winsorizar':
                # Substituir por limites
                q1 = serie.quantile(0.05)
                q99 = serie.quantile(0.95)
                df_tratado[coluna] = serie.clip(lower=q1, upper=q99)
            elif metodo_substituicao == 'mediana':
                mediana = serie.median()
                df_tratado.loc[outliers, coluna] = mediana
            elif metodo_substituicao == 'remover':
                df_tratado = df_tratado[~outliers]
            
            self.relatorio_limpeza[f'{coluna}_outliers'] = n_outliers
        
        return df_tratado
    
    def validar_consistencia_temporal(
        self,
        df: pd.DataFrame,
        coluna_data: str = 'data',
        frequencia: str = 'D'
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Valida e corrige consistência temporal da série.
        
        Parâmetros:
        -----------
        df : pd.DataFrame
            DataFrame com dados
        coluna_data : str
            Nome da coluna de data
        frequencia : str
            Frequência esperada ('D', 'M', 'Y')
            
        Retorna:
        --------
        Tuple com DataFrame corrigido e relatório
        """
        df_tratado = df.copy()
        relatorio = {}
        
        if coluna_data not in df_tratado.columns:
            return df_tratado, {'erro': 'Coluna de data não encontrada'}
        
        # Converter para datetime
        df_tratado[coluna_data] = pd.to_datetime(df_tratado[coluna_data])
        
        # Ordenar por data
        df_tratado = df_tratado.sort_values(coluna_data)
        
        # Verificar duplicatas
        duplicatas = df_tratado.duplicated(subset=[coluna_data], keep='first')
        n_duplicatas = duplicatas.sum()
        df_tratado = df_tratado[~duplicatas]
        
        relatorio['duplicatas_removidas'] = n_duplicatas
        
        # Verificar gaps
        datas_completas = pd.date_range(
            start=df_tratado[coluna_data].min(),
            end=df_tratado[coluna_data].max(),
            freq=frequencia
        )
        
        datas_existentes = set(df_tratado[coluna_data])
        datas_faltantes = set(datas_completas) - datas_existentes
        
        relatorio['datas_faltantes'] = len(datas_faltantes)
        
        return df_tratado, relatorio
    
    def limpar_dataset_completo(
        self,
        df: pd.DataFrame,
        colunas_numericas: Optional[List[str]] = None,
        coluna_data: str = 'data'
    ) -> pd.DataFrame:
        """
        Aplica pipeline completo de limpeza.
        
        Parâmetros:
        -----------
        df : pd.DataFrame
            DataFrame original
        colunas_numericas : List[str], opcional
            Colunas numéricas para tratar
        coluna_data : str
            Coluna de data
            
        Retorna:
        --------
        pd.DataFrame limpo
        """
        # Resetar relatório
        self.relatorio_limpeza = {}
        
        # 1. Validar consistência temporal
        if coluna_data in df.columns:
            df, relatorio_temporal = self.validar_consistencia_temporal(
                df, coluna_data
            )
            self.relatorio_limpeza.update(relatorio_temporal)
        
        # 2. Tratar valores faltantes
        df = self.tratar_valores_faltantes(df, colunas_numericas)
        
        # 3. Tratar outliers
        df = self.tratar_outliers(df, colunas_numericas)
        
        return df
    
    def gerar_relatorio(self) -> pd.DataFrame:
        """Gera relatório de limpeza como DataFrame."""
        return pd.DataFrame([self.relatorio_limpeza])


def limpar_dados_climaticos(df: pd.DataFrame) -> pd.DataFrame:
    """Função wrapper para limpeza de dados climáticos."""
    limpador = LimpadorDados(
        metodo_outlier='iqr',
        metodo_faltante='interpolacao'
    )
    return limpador.limpar_dataset_completo(df)


if __name__ == "__main__":
    # Teste com dados sintéticos
    np.random.seed(42)
    n = 100
    
    df_teste = pd.DataFrame({
        'data': pd.date_range('2020-01-01', periods=n, freq='D'),
        'temperatura': np.random.normal(25, 5, n),
        'precipitacao': np.abs(np.random.exponential(10, n))
    })
    
    # Inserir valores faltantes e outliers
    df_teste.loc[10:15, 'temperatura'] = np.nan
    df_teste.loc[50, 'temperatura'] = 100  # Outlier
    
    # Limpar
    limpador = LimpadorDados()
    df_limpo = limpador.limpar_dataset_completo(df_teste)
    
    print("Relatório de limpeza:")
    print(limpador.relatorio_limpeza)
    print("\nDados limpos:")
    print(df_limpo.describe())
