# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 10
Validação de dados
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple


class ValidadorDados:
    """Valida qualidade e consistência dos dados climáticos."""
    
    def __init__(self):
        # Limites físicos para variáveis climáticas
        self.limites = {
            'temperatura': (-20, 50),
            'precipitacao': (0, 500),
            'umidade': (0, 100),
            'pressao': (850, 1100),
            'velocidade_vento': (0, 100)
        }
    
    def validar_limites_fisicos(self, df: pd.DataFrame) -> Dict[str, int]:
        """Valida se valores estão dentro de limites físicos."""
        violacoes = {}
        for coluna in df.columns:
            for var, (min_val, max_val) in self.limites.items():
                if var in coluna.lower():
                    fora = ((df[coluna] < min_val) | (df[coluna] > max_val)).sum()
                    if fora > 0:
                        violacoes[coluna] = fora
        return violacoes
    
    def calcular_completude(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calcula percentual de completude por coluna."""
        total = len(df)
        completude = df.notna().sum() / total * 100
        return pd.DataFrame({'coluna': completude.index, 'completude_pct': completude.values})
    
    def validar_consistencia_temporal(self, df: pd.DataFrame, coluna_data: str = 'data') -> Dict:
        """Valida consistência temporal."""
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        df_sorted = df.sort_values(coluna_data)
        
        # Verificar gaps
        diffs = df_sorted[coluna_data].diff()
        gaps = diffs[diffs > pd.Timedelta(days=1)]
        
        return {
            'data_inicio': df_sorted[coluna_data].min(),
            'data_fim': df_sorted[coluna_data].max(),
            'num_gaps': len(gaps),
            'duplicatas': df.duplicated(subset=[coluna_data]).sum()
        }
    
    def gerar_relatorio_qualidade(self, df: pd.DataFrame) -> Dict:
        """Gera relatório completo de qualidade."""
        return {
            'total_registros': len(df),
            'colunas': list(df.columns),
            'valores_nulos': df.isna().sum().to_dict(),
            'violacoes_limites': self.validar_limites_fisicos(df),
            'completude': self.calcular_completude(df).to_dict()
        }


if __name__ == "__main__":
    np.random.seed(42)
    df_teste = pd.DataFrame({
        'data': pd.date_range('2020-01-01', periods=100),
        'temperatura': np.random.normal(25, 10, 100),
        'precipitacao': np.random.exponential(20, 100)
    })
    df_teste.loc[50, 'temperatura'] = 60  # Valor inválido
    
    validador = ValidadorDados()
    print(validador.gerar_relatorio_qualidade(df_teste))
