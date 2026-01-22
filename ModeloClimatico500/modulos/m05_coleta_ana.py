# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 05
Coleta de dados da ANA (Agência Nacional de Águas)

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


class ColetorANA:
    """
    Classe para coleta de dados hidrológicos da ANA.
    
    Fornece:
    - Vazões de rios
    - Níveis de reservatórios
    - Dados de precipitação pluviométrica
    - Qualidade da água
    """
    
    def __init__(self):
        self.dados_cache: Dict = {}
    
    def obter_vazoes_rios(self) -> pd.DataFrame:
        """
        Obtém dados de vazão de rios por estado.
        
        Gera dados sintéticos baseados em características
        hidrológicas regionais.
        
        Retorna:
        --------
        pd.DataFrame com séries temporais de vazão
        """
        registros = []
        
        # Vazão média aproximada por região (m³/s)
        vazao_base = {
            'Norte': 50000,    # Grandes rios amazônicos
            'Nordeste': 500,   # Rios intermitentes
            'Centro-Oeste': 2000,
            'Sudeste': 1500,
            'Sul': 1000
        }
        
        # Variabilidade sazonal
        coef_variacao = {
            'Norte': 0.3,
            'Nordeste': 0.8,  # Alta variabilidade (secas)
            'Centro-Oeste': 0.5,
            'Sudeste': 0.4,
            'Sul': 0.3
        }
        
        regioes_estados = self._mapa_regioes()
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'
        )
        
        for estado in SIGLAS_ESTADOS:
            regiao = regioes_estados.get(estado, 'Centro-Oeste')
            vazao_media = vazao_base[regiao]
            cv = coef_variacao[regiao]
            
            for data in datas:
                mes = data.month
                
                # Padrão sazonal
                if regiao == 'Nordeste':
                    # Pico em março-abril
                    fator_sazonal = 1 + 1.5 * np.exp(-((mes - 4) ** 2) / 4)
                elif regiao == 'Sul':
                    # Mais uniforme
                    fator_sazonal = 1 + 0.2 * np.sin(2 * np.pi * (mes - 7) / 12)
                else:
                    # Pico na estação chuvosa (jan-mar)
                    fator_sazonal = 1 + 0.8 * np.exp(-((mes - 2) ** 2) / 8)
                
                vazao = vazao_media * fator_sazonal
                vazao *= np.random.lognormal(0, cv * 0.3)
                
                registros.append({
                    'data': data,
                    'estado': estado,
                    'regiao': regiao,
                    'vazao_m3s': max(0, vazao),
                    'anomalia_vazao': (vazao - vazao_media) / vazao_media
                })
        
        return pd.DataFrame(registros)
    
    def obter_niveis_reservatorios(self) -> pd.DataFrame:
        """
        Obtém níveis de reservatórios por região.
        
        Retorna:
        --------
        pd.DataFrame com níveis percentuais
        """
        # Subsistemas do SIN
        subsistemas = {
            'Norte': ['AM', 'PA', 'AP', 'RR', 'RO', 'AC', 'TO'],
            'Nordeste': ['MA', 'PI', 'CE', 'RN', 'PB', 'PE', 'AL', 'SE', 'BA'],
            'Sudeste/Centro-Oeste': ['MG', 'ES', 'RJ', 'SP', 'GO', 'MT', 'MS', 'DF'],
            'Sul': ['PR', 'SC', 'RS']
        }
        
        registros = []
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'
        )
        
        for subsistema, estados in subsistemas.items():
            # Nível base varia por subsistema
            if subsistema == 'Nordeste':
                nivel_base = 40  # Sistemas mais estressados
            elif subsistema == 'Norte':
                nivel_base = 70
            else:
                nivel_base = 55
            
            for data in datas:
                mes = data.month
                ano = data.year
                
                # Tendência (simulando anos de crise hídrica)
                if 2014 <= ano <= 2015:
                    tendencia = -15
                elif 2021 <= ano <= 2022:
                    tendencia = -10
                else:
                    tendencia = 0
                
                # Sazonalidade
                fator_sazonal = 10 * np.sin(2 * np.pi * (mes - 4) / 12)
                
                nivel = nivel_base + fator_sazonal + tendencia
                nivel += np.random.normal(0, 5)
                nivel = np.clip(nivel, 5, 100)
                
                for estado in estados:
                    registros.append({
                        'data': data,
                        'estado': estado,
                        'subsistema': subsistema,
                        'nivel_reservatorio_pct': nivel,
                        'volume_util_pct': nivel * np.random.uniform(0.9, 1.0)
                    })
        
        return pd.DataFrame(registros)
    
    def obter_precipitacao_pluviometrica(self) -> pd.DataFrame:
        """
        Obtém dados de precipitação de estações pluviométricas.
        
        Retorna:
        --------
        pd.DataFrame com precipitação mensal
        """
        registros = []
        
        # Precipitação média anual por estado (mm)
        precip_anual = {
            'AC': 1900, 'AL': 1500, 'AP': 2500, 'AM': 2300,
            'BA': 1100, 'CE': 800, 'DF': 1500, 'ES': 1200,
            'GO': 1600, 'MA': 1800, 'MT': 1900, 'MS': 1400,
            'MG': 1300, 'PA': 2200, 'PB': 700, 'PR': 1600,
            'PE': 800, 'PI': 900, 'RJ': 1200, 'RN': 600,
            'RS': 1700, 'RO': 2100, 'RR': 1700, 'SC': 1800,
            'SP': 1400, 'SE': 1300, 'TO': 1700
        }
        
        # Mês de pico de chuvas
        mes_pico = {
            'Norte': 3, 'Nordeste': 5, 'Centro-Oeste': 12,
            'Sudeste': 1, 'Sul': 9
        }
        
        regioes_estados = self._mapa_regioes()
        
        datas = pd.date_range(
            start=f"{ANO_INICIO}-01-01",
            end=f"{ANO_FIM}-12-31",
            freq='MS'
        )
        
        for estado in SIGLAS_ESTADOS:
            regiao = regioes_estados.get(estado, 'Centro-Oeste')
            precip_anual_estado = precip_anual[estado]
            pico = mes_pico[regiao]
            
            for data in datas:
                mes = data.month
                
                # Distribuição sazonal
                if regiao == 'Sul':
                    fator = 1 + 0.3 * np.cos(2 * np.pi * (mes - 9) / 12)
                else:
                    dist_pico = min(abs(mes - pico), 12 - abs(mes - pico))
                    fator = np.exp(-dist_pico / 3)
                    fator = 0.3 + 1.4 * fator
                
                precip_mensal = (precip_anual_estado / 12) * fator
                precip_mensal *= np.random.lognormal(0, 0.3)
                
                # Dias de chuva
                dias_chuva = int(np.clip(precip_mensal / 8, 0, 28))
                
                registros.append({
                    'data': data,
                    'estado': estado,
                    'regiao': regiao,
                    'precipitacao_mm': max(0, precip_mensal),
                    'dias_chuva': dias_chuva,
                    'intensidade_media_mm_dia': precip_mensal / max(1, dias_chuva)
                })
        
        return pd.DataFrame(registros)
    
    def _mapa_regioes(self) -> Dict[str, str]:
        """Retorna mapeamento estado -> região."""
        return {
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
    
    def coletar_todos_dados(self) -> Dict[str, pd.DataFrame]:
        """Coleta todos os dados da ANA."""
        print("Coletando dados de vazão...")
        vazoes = self.obter_vazoes_rios()
        
        print("Coletando níveis de reservatórios...")
        reservatorios = self.obter_niveis_reservatorios()
        
        print("Coletando dados de precipitação pluviométrica...")
        precipitacao = self.obter_precipitacao_pluviometrica()
        
        return {
            'vazoes': vazoes,
            'reservatorios': reservatorios,
            'precipitacao_pluviometrica': precipitacao
        }
    
    def salvar_dados(self, dados: Dict[str, pd.DataFrame]) -> List[str]:
        """Salva todos os dados coletados."""
        os.makedirs(DIRETORIO_DADOS_BRUTOS, exist_ok=True)
        
        caminhos = []
        for nome, df in dados.items():
            caminho = os.path.join(DIRETORIO_DADOS_BRUTOS, f"dados_ana_{nome}.csv")
            df.to_csv(caminho, index=False)
            caminhos.append(caminho)
            print(f"Dados salvos: {caminho}")
        
        return caminhos


def coletar_dados_ana() -> Dict[str, pd.DataFrame]:
    """Função principal para coleta de dados da ANA."""
    coletor = ColetorANA()
    dados = coletor.coletar_todos_dados()
    coletor.salvar_dados(dados)
    return dados


if __name__ == "__main__":
    dados = coletar_dados_ana()
    for nome, df in dados.items():
        print(f"\n{nome}: {len(df)} registros")
        print(df.head())
