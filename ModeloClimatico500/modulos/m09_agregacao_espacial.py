# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 09
Agregação espacial de dados
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, List

from .m01_config import REGIOES_BRASIL, ESTADOS_BRASIL


class AgregadorEspacial:
    """Agrega dados por estado e região."""
    
    def __init__(self):
        self.regioes = REGIOES_BRASIL
    
    def agregar_por_estado(self, df: pd.DataFrame, coluna_estado: str = 'estado') -> pd.DataFrame:
        """Agrega dados por estado."""
        colunas_num = df.select_dtypes(include=[np.number]).columns
        return df.groupby(coluna_estado)[colunas_num].agg(['mean', 'std', 'min', 'max']).reset_index()
    
    def agregar_por_regiao(self, df: pd.DataFrame, coluna_estado: str = 'estado') -> pd.DataFrame:
        """Agrega dados por região do Brasil."""
        df = df.copy()
        
        # Mapear estado para região
        estado_para_regiao = {}
        for regiao, estados in self.regioes.items():
            for estado in estados:
                estado_para_regiao[estado] = regiao
        
        df['regiao'] = df[coluna_estado].map(estado_para_regiao)
        
        colunas_num = df.select_dtypes(include=[np.number]).columns
        return df.groupby('regiao')[colunas_num].agg(['mean', 'std', 'sum']).reset_index()
    
    def calcular_ranking_estados(self, df: pd.DataFrame, coluna_valor: str, coluna_estado: str = 'estado') -> pd.DataFrame:
        """Calcula ranking de estados por valor."""
        ranking = df.groupby(coluna_estado)[coluna_valor].mean().sort_values(ascending=False)
        ranking_df = ranking.reset_index()
        ranking_df['ranking'] = range(1, len(ranking_df) + 1)
        ranking_df['nome_estado'] = ranking_df[coluna_estado].map(ESTADOS_BRASIL)
        return ranking_df
    
    def calcular_estatisticas_espaciais(self, df: pd.DataFrame, coluna_valor: str, coluna_estado: str = 'estado') -> Dict:
        """Calcula estatísticas espaciais."""
        medias = df.groupby(coluna_estado)[coluna_valor].mean()
        return {
            'media_nacional': medias.mean(),
            'desvio_entre_estados': medias.std(),
            'coef_variacao_espacial': medias.std() / medias.mean(),
            'estado_maximo': medias.idxmax(),
            'estado_minimo': medias.idxmin(),
            'amplitude_espacial': medias.max() - medias.min()
        }


if __name__ == "__main__":
    np.random.seed(42)
    from .m01_config import SIGLAS_ESTADOS
    
    df_teste = pd.DataFrame({
        'estado': np.repeat(SIGLAS_ESTADOS, 12),
        'precipitacao': np.random.exponential(100, 27 * 12)
    })
    
    agregador = AgregadorEspacial()
    print(agregador.agregar_por_regiao(df_teste))
