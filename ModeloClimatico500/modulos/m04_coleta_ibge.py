# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 04
Coleta de dados do IBGE (Instituto Brasileiro de Geografia e Estatística)

Autor: Luiz Tiago Wilcke
"""

import os
import json
import requests
import geopandas as gpd
import pandas as pd
import numpy as np
from typing import Dict, Optional

from .m01_config import (
    DIRETORIO_DADOS_BRUTOS,
    ESTADOS_BRASIL,
    SIGLAS_ESTADOS
)


class ColetorIBGE:
    """
    Classe para coleta de dados geográficos e demográficos do IBGE.
    
    Fornece:
    - Malha geográfica dos estados (shapefile)
    - Dados demográficos
    - Área e população por estado
    """
    
    URL_GEOJSON_ESTADOS = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
    URL_API_IBGE = "https://servicodados.ibge.gov.br/api/v3"
    
    def __init__(self):
        self.sessao = requests.Session()
        self.gdf_estados: Optional[gpd.GeoDataFrame] = None
    
    def obter_malha_estados(self) -> gpd.GeoDataFrame:
        """
        Obtém a malha geográfica dos estados do Brasil.
        
        Retorna:
        --------
        GeoDataFrame com geometrias dos estados
        """
        try:
            # Tentar baixar GeoJSON
            resposta = self.sessao.get(self.URL_GEOJSON_ESTADOS, timeout=30)
            resposta.raise_for_status()
            
            geojson = resposta.json()
            gdf = gpd.GeoDataFrame.from_features(geojson['features'])
            
            # Padronizar nomes das colunas
            if 'sigla' in gdf.columns:
                gdf = gdf.rename(columns={'sigla': 'estado'})
            elif 'name' in gdf.columns:
                # Mapear nomes para siglas
                nome_para_sigla = {v: k for k, v in ESTADOS_BRASIL.items()}
                gdf['estado'] = gdf['name'].map(nome_para_sigla)
            
            gdf = gdf.set_crs(epsg=4326)
            self.gdf_estados = gdf
            
            return gdf
            
        except Exception as e:
            print(f"Erro ao baixar malha: {e}")
            return self._gerar_malha_sintetica()
    
    def _gerar_malha_sintetica(self) -> gpd.GeoDataFrame:
        """
        Gera malha sintética dos estados para fallback.
        
        Usa coordenadas aproximadas das capitais para criar
        polígonos simplificados.
        """
        from shapely.geometry import Polygon, box
        
        # Bounding boxes aproximados dos estados
        bboxes = {
            'AC': (-73.99, -11.14, -66.62, -7.12),
            'AL': (-38.24, -10.50, -35.17, -8.81),
            'AP': (-54.87, -1.22, -49.87, 4.44),
            'AM': (-73.80, -9.81, -56.10, 2.25),
            'BA': (-46.62, -18.35, -37.34, -8.53),
            'CE': (-41.42, -7.86, -37.25, -2.78),
            'DF': (-48.29, -16.05, -47.31, -15.50),
            'ES': (-41.88, -21.30, -39.68, -17.89),
            'GO': (-53.25, -19.50, -45.90, -12.39),
            'MA': (-48.76, -10.26, -41.80, -1.04),
            'MT': (-61.63, -18.04, -50.22, -7.35),
            'MS': (-58.17, -24.07, -53.26, -17.17),
            'MG': (-51.05, -22.92, -39.86, -14.23),
            'PA': (-58.90, -9.86, -46.06, 2.59),
            'PB': (-38.77, -8.30, -34.79, -6.02),
            'PR': (-54.62, -26.72, -48.02, -22.52),
            'PE': (-41.36, -9.48, -34.81, -7.15),
            'PI': (-45.99, -10.93, -40.37, -2.74),
            'RJ': (-44.89, -23.37, -40.96, -20.76),
            'RN': (-38.58, -6.98, -34.97, -4.83),
            'RS': (-57.64, -33.75, -49.69, -27.08),
            'RO': (-66.62, -13.69, -59.77, -7.97),
            'RR': (-64.82, 0.98, -58.88, 5.27),
            'SC': (-53.84, -29.35, -48.56, -25.96),
            'SP': (-53.11, -25.31, -44.16, -19.78),
            'SE': (-38.25, -11.57, -36.39, -9.51),
            'TO': (-50.73, -13.47, -45.73, -5.17)
        }
        
        geometrias = []
        estados = []
        nomes = []
        
        for sigla, bbox in bboxes.items():
            geometrias.append(box(*bbox))
            estados.append(sigla)
            nomes.append(ESTADOS_BRASIL[sigla])
        
        gdf = gpd.GeoDataFrame({
            'estado': estados,
            'nome': nomes,
            'geometry': geometrias
        }, crs='EPSG:4326')
        
        self.gdf_estados = gdf
        return gdf
    
    def obter_dados_demograficos(self) -> pd.DataFrame:
        """
        Obtém dados demográficos por estado.
        
        Retorna:
        --------
        pd.DataFrame com população, área e densidade
        """
        # Dados aproximados do IBGE 2022
        dados_demograficos = {
            'AC': {'populacao': 906876, 'area_km2': 164123.040},
            'AL': {'populacao': 3365351, 'area_km2': 27848.140},
            'AP': {'populacao': 877613, 'area_km2': 142828.520},
            'AM': {'populacao': 4269995, 'area_km2': 1559167.878},
            'BA': {'populacao': 14985284, 'area_km2': 564760.427},
            'CE': {'populacao': 9240580, 'area_km2': 148894.447},
            'DF': {'populacao': 3094325, 'area_km2': 5760.783},
            'ES': {'populacao': 4108508, 'area_km2': 46074.444},
            'GO': {'populacao': 7206589, 'area_km2': 340242.859},
            'MA': {'populacao': 7153262, 'area_km2': 331937.450},
            'MT': {'populacao': 3567234, 'area_km2': 903378.292},
            'MS': {'populacao': 2839188, 'area_km2': 357145.531},
            'MG': {'populacao': 21411923, 'area_km2': 586521.121},
            'PA': {'populacao': 8777124, 'area_km2': 1245870.798},
            'PB': {'populacao': 4059905, 'area_km2': 56467.242},
            'PR': {'populacao': 11597484, 'area_km2': 199307.922},
            'PE': {'populacao': 9674793, 'area_km2': 98076.021},
            'PI': {'populacao': 3289290, 'area_km2': 251616.823},
            'RJ': {'populacao': 17503832, 'area_km2': 43750.425},
            'RN': {'populacao': 3560903, 'area_km2': 52809.602},
            'RS': {'populacao': 11466630, 'area_km2': 281707.151},
            'RO': {'populacao': 1815278, 'area_km2': 237765.293},
            'RR': {'populacao': 652713, 'area_km2': 224273.831},
            'SC': {'populacao': 7609601, 'area_km2': 95730.684},
            'SP': {'populacao': 46649132, 'area_km2': 248219.485},
            'SE': {'populacao': 2338474, 'area_km2': 21938.188},
            'TO': {'populacao': 1607363, 'area_km2': 277466.763}
        }
        
        registros = []
        for estado, dados in dados_demograficos.items():
            densidade = dados['populacao'] / dados['area_km2']
            registros.append({
                'estado': estado,
                'nome_estado': ESTADOS_BRASIL[estado],
                'populacao': dados['populacao'],
                'area_km2': dados['area_km2'],
                'densidade_demografica': densidade
            })
        
        return pd.DataFrame(registros)
    
    def obter_uso_solo(self) -> pd.DataFrame:
        """
        Obtém dados de uso do solo por estado (estimativas).
        
        Retorna:
        --------
        pd.DataFrame com percentuais de uso do solo
        """
        # Estimativas baseadas em dados do IBGE/MapBiomas
        uso_solo = {
            'AC': {'floresta': 87, 'agropecuaria': 10, 'urbano': 1, 'outros': 2},
            'AL': {'floresta': 12, 'agropecuaria': 65, 'urbano': 5, 'outros': 18},
            'AP': {'floresta': 95, 'agropecuaria': 2, 'urbano': 1, 'outros': 2},
            'AM': {'floresta': 96, 'agropecuaria': 2, 'urbano': 0.5, 'outros': 1.5},
            'BA': {'floresta': 20, 'agropecuaria': 55, 'urbano': 3, 'outros': 22},
            'CE': {'floresta': 8, 'agropecuaria': 50, 'urbano': 4, 'outros': 38},
            'DF': {'floresta': 25, 'agropecuaria': 45, 'urbano': 25, 'outros': 5},
            'ES': {'floresta': 25, 'agropecuaria': 50, 'urbano': 8, 'outros': 17},
            'GO': {'floresta': 15, 'agropecuaria': 70, 'urbano': 3, 'outros': 12},
            'MA': {'floresta': 40, 'agropecuaria': 45, 'urbano': 2, 'outros': 13},
            'MT': {'floresta': 55, 'agropecuaria': 38, 'urbano': 1, 'outros': 6},
            'MS': {'floresta': 25, 'agropecuaria': 65, 'urbano': 2, 'outros': 8},
            'MG': {'floresta': 18, 'agropecuaria': 60, 'urbano': 4, 'outros': 18},
            'PA': {'floresta': 75, 'agropecuaria': 18, 'urbano': 1, 'outros': 6},
            'PB': {'floresta': 10, 'agropecuaria': 55, 'urbano': 5, 'outros': 30},
            'PR': {'floresta': 15, 'agropecuaria': 70, 'urbano': 5, 'outros': 10},
            'PE': {'floresta': 8, 'agropecuaria': 55, 'urbano': 6, 'outros': 31},
            'PI': {'floresta': 12, 'agropecuaria': 55, 'urbano': 2, 'outros': 31},
            'RJ': {'floresta': 30, 'agropecuaria': 35, 'urbano': 15, 'outros': 20},
            'RN': {'floresta': 8, 'agropecuaria': 50, 'urbano': 5, 'outros': 37},
            'RS': {'floresta': 12, 'agropecuaria': 72, 'urbano': 5, 'outros': 11},
            'RO': {'floresta': 65, 'agropecuaria': 28, 'urbano': 2, 'outros': 5},
            'RR': {'floresta': 80, 'agropecuaria': 12, 'urbano': 1, 'outros': 7},
            'SC': {'floresta': 30, 'agropecuaria': 55, 'urbano': 7, 'outros': 8},
            'SP': {'floresta': 18, 'agropecuaria': 55, 'urbano': 12, 'outros': 15},
            'SE': {'floresta': 10, 'agropecuaria': 60, 'urbano': 6, 'outros': 24},
            'TO': {'floresta': 45, 'agropecuaria': 45, 'urbano': 1, 'outros': 9}
        }
        
        registros = []
        for estado, dados in uso_solo.items():
            registros.append({
                'estado': estado,
                'floresta_pct': dados['floresta'],
                'agropecuaria_pct': dados['agropecuaria'],
                'urbano_pct': dados['urbano'],
                'outros_pct': dados['outros']
            })
        
        return pd.DataFrame(registros)
    
    def coletar_todos_dados(self) -> Dict:
        """
        Coleta todos os dados do IBGE.
        
        Retorna:
        --------
        Dict com GeoDataFrame da malha e DataFrames de dados
        """
        print("Obtendo malha geográfica dos estados...")
        malha = self.obter_malha_estados()
        
        print("Obtendo dados demográficos...")
        demograficos = self.obter_dados_demograficos()
        
        print("Obtendo dados de uso do solo...")
        uso_solo = self.obter_uso_solo()
        
        return {
            'malha_estados': malha,
            'demograficos': demograficos,
            'uso_solo': uso_solo
        }
    
    def salvar_dados(self, dados: Dict) -> None:
        """Salva todos os dados coletados."""
        os.makedirs(DIRETORIO_DADOS_BRUTOS, exist_ok=True)
        
        # Salvar malha como GeoJSON
        malha = dados['malha_estados']
        caminho_malha = os.path.join(DIRETORIO_DADOS_BRUTOS, "malha_estados.geojson")
        malha.to_file(caminho_malha, driver='GeoJSON')
        print(f"Malha salva: {caminho_malha}")
        
        # Salvar dados demográficos
        demograficos = dados['demograficos']
        caminho_demo = os.path.join(DIRETORIO_DADOS_BRUTOS, "dados_demograficos.csv")
        demograficos.to_csv(caminho_demo, index=False)
        print(f"Demográficos salvos: {caminho_demo}")
        
        # Salvar uso do solo
        uso_solo = dados['uso_solo']
        caminho_uso = os.path.join(DIRETORIO_DADOS_BRUTOS, "uso_solo.csv")
        uso_solo.to_csv(caminho_uso, index=False)
        print(f"Uso do solo salvo: {caminho_uso}")


def coletar_dados_ibge() -> Dict:
    """Função principal para coleta de dados do IBGE."""
    coletor = ColetorIBGE()
    dados = coletor.coletar_todos_dados()
    coletor.salvar_dados(dados)
    return dados


if __name__ == "__main__":
    dados = coletar_dados_ibge()
    print("\nMalha dos estados:")
    print(dados['malha_estados'].head())
    print("\nDados demográficos:")
    print(dados['demograficos'].head())
