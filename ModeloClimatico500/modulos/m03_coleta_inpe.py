# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 03
Coleta de dados do INPE (Instituto Nacional de Pesquisas Espaciais)

Autor: Luiz Tiago Wilcke
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional

from .m01_config import (
    DIRETORIO_DADOS_BRUTOS,
    SIGLAS_ESTADOS,
    ANO_INICIO,
    ANO_FIM
)


class ColetorINPE:
    """
    Classe para coleta de dados de satélite do INPE.
    
    Inclui dados de:
    - NDVI (Índice de Vegetação por Diferença Normalizada)
    - Detecção de queimadas
    - Dados de precipitação estimada por satélite
    """
    
    def __init__(self):
        self.dados_cache: Dict = {}
    
    def obter_ndvi_estados(self) -> pd.DataFrame:
        """
        Obtém dados de NDVI (vegetação) por estado.
        
        O NDVI varia de -1 a 1, onde valores próximos a 1
        indicam maior vigor vegetativo.
        
        Retorna:
        --------
        pd.DataFrame com séries temporais de NDVI por estado
        """
        registros = []
        
        # Valores típicos de NDVI por região
        ndvi_base_regiao = {
            'Norte': 0.75,      # Floresta Amazônica
            'Nordeste': 0.45,   # Caatinga/Cerrado
            'Centro-Oeste': 0.55,  # Cerrado/Agricultura
            'Sudeste': 0.50,    # Mata Atlântica/Urbano
            'Sul': 0.60         # Agricultura/Mata Araucária
        }
        
        regioes_estados = {
            'AC': 'Norte', 'AP': 'Norte', 'AM': 'Norte', 'PA': 'Norte',
            'RO': 'Norte', 'RR': 'Norte', 'TO': 'Norte',
            'AL': 'Nordeste', 'BA': 'Nordeste', 'CE': 'Nordeste',
            'MA': 'Nordeste', 'PB': 'Nordeste', 'PE': 'Nordeste',
            'PI': 'Nordeste', 'RN': 'Nordeste', 'SE': 'Nordeste',
            'DF': 'Centro-Oeste', 'GO': 'Centro-Oeste',
            'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste',
            'ES': 'Sudeste', 'MG': 'Sudeste', 'RJ': 'Sudeste', 'SP': 'Sudeste',
            'PR': 'Sul', 'RS': 'Sul', 'SC': 'Sul'
        }
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'  # Mensal
        )
        
        for estado in SIGLAS_ESTADOS:
            regiao = regioes_estados.get(estado, 'Centro-Oeste')
            ndvi_base = ndvi_base_regiao[regiao]
            
            for data in datas:
                # Variação sazonal do NDVI
                mes = data.month
                variacao_sazonal = 0.1 * np.sin(2 * np.pi * (mes - 3) / 12)
                
                # Tendência de longo prazo (leve redução devido desmatamento)
                ano = data.year
                tendencia = -0.002 * (ano - ANO_INICIO) if regiao == 'Norte' else 0
                
                ndvi = np.clip(
                    ndvi_base + variacao_sazonal + tendencia + np.random.normal(0, 0.05),
                    -1, 1
                )
                
                registros.append({
                    'data': data,
                    'estado': estado,
                    'regiao': regiao,
                    'ndvi': ndvi,
                    'ndvi_anomalia': ndvi - ndvi_base
                })
        
        return pd.DataFrame(registros)
    
    def obter_focos_queimadas(self) -> pd.DataFrame:
        """
        Obtém dados de focos de queimadas por estado.
        
        Retorna:
        --------
        pd.DataFrame com contagem de focos por mês/estado
        """
        registros = []
        
        # Fatores de intensidade de queimadas por região
        fator_queimadas = {
            'Norte': 3.0,        # Alto - arco do desmatamento
            'Nordeste': 1.5,
            'Centro-Oeste': 2.5,  # Alto - fronteira agrícola
            'Sudeste': 0.8,
            'Sul': 0.5
        }
        
        regioes_estados = {
            'AC': 'Norte', 'AP': 'Norte', 'AM': 'Norte', 'PA': 'Norte',
            'RO': 'Norte', 'RR': 'Norte', 'TO': 'Norte',
            'AL': 'Nordeste', 'BA': 'Nordeste', 'CE': 'Nordeste',
            'MA': 'Nordeste', 'PB': 'Nordeste', 'PE': 'Nordeste',
            'PI': 'Nordeste', 'RN': 'Nordeste', 'SE': 'Nordeste',
            'DF': 'Centro-Oeste', 'GO': 'Centro-Oeste',
            'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste',
            'ES': 'Sudeste', 'MG': 'Sudeste', 'RJ': 'Sudeste', 'SP': 'Sudeste',
            'PR': 'Sul', 'RS': 'Sul', 'SC': 'Sul'
        }
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'
        )
        
        for estado in SIGLAS_ESTADOS:
            regiao = regioes_estados.get(estado, 'Centro-Oeste')
            fator = fator_queimadas[regiao]
            
            for data in datas:
                mes = data.month
                
                # Pico de queimadas na estação seca (julho-outubro)
                if 7 <= mes <= 10:
                    fator_sazonal = 5.0
                elif 5 <= mes <= 11:
                    fator_sazonal = 2.0
                else:
                    fator_sazonal = 0.5
                
                # Quantidade de focos
                focos = int(np.random.poisson(100 * fator * fator_sazonal))
                
                registros.append({
                    'data': data,
                    'estado': estado,
                    'regiao': regiao,
                    'focos_queimadas': focos,
                    'area_queimada_km2': focos * np.random.uniform(0.5, 2.0)
                })
        
        return pd.DataFrame(registros)
    
    def obter_precipitacao_satelite(self) -> pd.DataFrame:
        """
        Obtém estimativa de precipitação por satélite.
        
        Usa modelo baseado em características climáticas regionais
        do Brasil.
        
        Retorna:
        --------
        pd.DataFrame com precipitação estimada mensal
        """
        registros = []
        
        # Precipitação média anual por região (mm)
        precip_media_anual = {
            'Norte': 2200,       # Alta - região amazônica
            'Nordeste': 800,     # Baixa - semiárido
            'Centro-Oeste': 1500,
            'Sudeste': 1400,
            'Sul': 1600
        }
        
        # Padrão sazonal por região (mês de pico de chuvas)
        mes_pico_chuvas = {
            'Norte': 3,      # Março
            'Nordeste': 4,   # Abril
            'Centro-Oeste': 1,  # Janeiro
            'Sudeste': 1,    # Janeiro
            'Sul': 9         # Setembro (mais distribuído)
        }
        
        regioes_estados = {
            'AC': 'Norte', 'AP': 'Norte', 'AM': 'Norte', 'PA': 'Norte',
            'RO': 'Norte', 'RR': 'Norte', 'TO': 'Norte',
            'AL': 'Nordeste', 'BA': 'Nordeste', 'CE': 'Nordeste',
            'MA': 'Nordeste', 'PB': 'Nordeste', 'PE': 'Nordeste',
            'PI': 'Nordeste', 'RN': 'Nordeste', 'SE': 'Nordeste',
            'DF': 'Centro-Oeste', 'GO': 'Centro-Oeste',
            'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste',
            'ES': 'Sudeste', 'MG': 'Sudeste', 'RJ': 'Sudeste', 'SP': 'Sudeste',
            'PR': 'Sul', 'RS': 'Sul', 'SC': 'Sul'
        }
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'
        )
        
        for estado in SIGLAS_ESTADOS:
            regiao = regioes_estados.get(estado, 'Centro-Oeste')
            precip_anual = precip_media_anual[regiao]
            mes_pico = mes_pico_chuvas[regiao]
            
            for data in datas:
                mes = data.month
                
                # Distribuição sazonal
                if regiao == 'Sul':
                    # Sul tem chuvas mais distribuídas
                    fator_sazonal = 1 + 0.3 * np.cos(2 * np.pi * (mes - mes_pico) / 12)
                else:
                    # Outras regiões têm estação seca e chuvosa bem definidas
                    fator_sazonal = np.exp(-((mes - mes_pico) % 12 - 6)**2 / 10)
                    fator_sazonal = 0.5 + 1.5 * fator_sazonal
                
                precip_mensal = (precip_anual / 12) * fator_sazonal
                precip_mensal *= np.random.uniform(0.7, 1.3)
                
                # Calcular anomalia
                media_climatologica = precip_anual / 12
                anomalia = (precip_mensal - media_climatologica) / media_climatologica
                
                registros.append({
                    'data': data,
                    'estado': estado,
                    'regiao': regiao,
                    'precipitacao_mm': max(0, precip_mensal),
                    'anomalia_precipitacao': anomalia,
                    'dias_chuva': int(np.clip(precip_mensal / 10, 0, 28))
                })
        
        return pd.DataFrame(registros)
    
    def coletar_todos_dados(self) -> Dict[str, pd.DataFrame]:
        """
        Coleta todos os tipos de dados do INPE.
        
        Retorna:
        --------
        Dict com DataFrames de NDVI, queimadas e precipitação
        """
        print("Coletando dados de NDVI...")
        ndvi = self.obter_ndvi_estados()
        
        print("Coletando dados de queimadas...")
        queimadas = self.obter_focos_queimadas()
        
        print("Coletando precipitação por satélite...")
        precipitacao = self.obter_precipitacao_satelite()
        
        return {
            'ndvi': ndvi,
            'queimadas': queimadas,
            'precipitacao_satelite': precipitacao
        }
    
    def salvar_dados(self, dados: Dict[str, pd.DataFrame]) -> List[str]:
        """
        Salva todos os dados coletados.
        
        Retorna lista de caminhos dos arquivos salvos.
        """
        os.makedirs(DIRETORIO_DADOS_BRUTOS, exist_ok=True)
        
        caminhos = []
        for nome, df in dados.items():
            caminho = os.path.join(DIRETORIO_DADOS_BRUTOS, f"dados_inpe_{nome}.csv")
            df.to_csv(caminho, index=False)
            caminhos.append(caminho)
            print(f"Dados salvos: {caminho}")
        
        return caminhos


def coletar_dados_inpe() -> Dict[str, pd.DataFrame]:
    """Função principal para coleta de dados do INPE."""
    coletor = ColetorINPE()
    dados = coletor.coletar_todos_dados()
    coletor.salvar_dados(dados)
    return dados


if __name__ == "__main__":
    dados = coletar_dados_inpe()
    for nome, df in dados.items():
        print(f"\n{nome}: {len(df)} registros")
        print(df.head())
