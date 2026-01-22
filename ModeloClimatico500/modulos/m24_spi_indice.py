# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 24
Índice Padronizado de Precipitação (SPI)
Autor: Luiz Tiago Wilcke
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, List, Tuple


class CalculadorSPI:
    """Calcula o Índice Padronizado de Precipitação (SPI)."""
    
    # Classificação SPI
    CLASSIFICACAO = {
        (2.0, np.inf): 'Extremamente úmido',
        (1.5, 2.0): 'Muito úmido',
        (1.0, 1.5): 'Moderadamente úmido',
        (-1.0, 1.0): 'Normal',
        (-1.5, -1.0): 'Moderadamente seco',
        (-2.0, -1.5): 'Muito seco',
        (-np.inf, -2.0): 'Extremamente seco'
    }
    
    def __init__(self, escala_temporal: int = 3):
        """
        escala_temporal: número de meses (1, 3, 6, 12, 24)
        """
        self.escala = escala_temporal
        self.parametros_gamma: Dict = {}
    
    def _calcular_media_movel(self, precipitacao: np.ndarray) -> np.ndarray:
        """Calcula soma móvel para a escala temporal."""
        if self.escala == 1:
            return precipitacao
        return pd.Series(precipitacao).rolling(self.escala).sum().values
    
    def calcular_spi(self, precipitacao: np.ndarray) -> np.ndarray:
        """
        Calcula SPI para série de precipitação mensal.
        
        SPI = (P - μ) / σ (após transformação para normal)
        """
        # Soma móvel
        precip_acumulada = self._calcular_media_movel(precipitacao)
        
        # Ajustar Gamma para cada mês
        spi = np.full_like(precip_acumulada, np.nan)
        
        for i in range(self.escala - 1, len(precipitacao)):
            valor = precip_acumulada[i]
            if np.isnan(valor) or valor <= 0:
                continue
            
            # Ajustar Gamma
            mes = i % 12
            if mes not in self.parametros_gamma:
                # Usar distribuição empírica
                dados_validos = precip_acumulada[~np.isnan(precip_acumulada)]
                dados_validos = dados_validos[dados_validos > 0]
                if len(dados_validos) > 2:
                    forma, _, escala = stats.gamma.fit(dados_validos, floc=0)
                    self.parametros_gamma[mes] = (forma, escala)
                else:
                    continue
            
            forma, escala = self.parametros_gamma[mes]
            
            # Probabilidade acumulada
            p = stats.gamma.cdf(valor, forma, scale=escala)
            
            # Transformar para normal padrão
            spi[i] = stats.norm.ppf(p)
        
        return np.clip(spi, -3.5, 3.5)
    
    def classificar_spi(self, valor_spi: float) -> str:
        """Classifica valor de SPI."""
        for (lim_inf, lim_sup), classe in self.CLASSIFICACAO.items():
            if lim_inf <= valor_spi < lim_sup:
                return classe
        return 'Normal'
    
    def analisar_secas(self, spi: np.ndarray, datas: pd.DatetimeIndex) -> pd.DataFrame:
        """Identifica e caracteriza períodos de seca."""
        secas = []
        em_seca = False
        inicio = None
        
        for i, (data, valor) in enumerate(zip(datas, spi)):
            if np.isnan(valor):
                continue
            
            if valor < -1.0:
                if not em_seca:
                    em_seca = True
                    inicio = i
            else:
                if em_seca:
                    secas.append({
                        'inicio': datas[inicio],
                        'fim': datas[i-1],
                        'duracao_meses': i - inicio,
                        'intensidade_media': np.nanmean(spi[inicio:i]),
                        'intensidade_minima': np.nanmin(spi[inicio:i])
                    })
                    em_seca = False
        
        return pd.DataFrame(secas)


def calcular_spi_estados(df: pd.DataFrame, col_estado: str = 'estado', col_precip: str = 'precipitacao', escala: int = 3) -> pd.DataFrame:
    """Calcula SPI para cada estado."""
    resultados = []
    
    for estado in df[col_estado].unique():
        dados_estado = df[df[col_estado] == estado].sort_values('data')
        calc = CalculadorSPI(escala)
        spi = calc.calcular_spi(dados_estado[col_precip].values)
        
        for i, (_, row) in enumerate(dados_estado.iterrows()):
            resultados.append({
                'data': row['data'],
                'estado': estado,
                'spi': spi[i] if i < len(spi) else np.nan,
                'classificacao': calc.classificar_spi(spi[i]) if i < len(spi) and not np.isnan(spi[i]) else 'N/A'
            })
    
    return pd.DataFrame(resultados)


if __name__ == "__main__":
    np.random.seed(42)
    precip = np.random.gamma(5, 20, 120)  # 10 anos
    
    calc = CalculadorSPI(escala=3)
    spi = calc.calcular_spi(precip)
    
    print(f"SPI médio: {np.nanmean(spi):.3f}")
    print(f"SPI mínimo: {np.nanmin(spi):.3f}")
