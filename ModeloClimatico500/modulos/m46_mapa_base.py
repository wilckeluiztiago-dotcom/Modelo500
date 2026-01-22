# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 46: Mapa base do Brasil. Autor: Luiz Tiago Wilcke"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, Optional, Tuple

try:
    import geopandas as gpd
    from shapely.geometry import box
    GEOPANDAS_DISPONIVEL = True
except ImportError:
    GEOPANDAS_DISPONIVEL = False

from .m01_config import DIRETORIO_DADOS_BRUTOS, ESTADOS_BRASIL, DIRETORIO_SAIDA_MAPAS


class MapaBaseBrasil:
    """Carrega e gerencia mapa base do Brasil."""
    
    def __init__(self):
        self.gdf_estados: Optional[gpd.GeoDataFrame] = None
        self.carregado = False
    
    def carregar_malha(self, caminho: str = None) -> bool:
        """Carrega malha dos estados."""
        if not GEOPANDAS_DISPONIVEL:
            return False
        
        if caminho is None:
            caminho = os.path.join(DIRETORIO_DADOS_BRUTOS, "malha_estados.geojson")
        
        if os.path.exists(caminho):
            self.gdf_estados = gpd.read_file(caminho)
        else:
            self.gdf_estados = self._criar_malha_sintetica()
        
        self.carregado = True
        return True
    
    def _criar_malha_sintetica(self) -> gpd.GeoDataFrame:
        """Cria malha simplificada dos estados."""
        bboxes = {
            'AC': (-73.99, -11.14, -66.62, -7.12), 'AL': (-38.24, -10.50, -35.17, -8.81),
            'AP': (-54.87, -1.22, -49.87, 4.44), 'AM': (-73.80, -9.81, -56.10, 2.25),
            'BA': (-46.62, -18.35, -37.34, -8.53), 'CE': (-41.42, -7.86, -37.25, -2.78),
            'DF': (-48.29, -16.05, -47.31, -15.50), 'ES': (-41.88, -21.30, -39.68, -17.89),
            'GO': (-53.25, -19.50, -45.90, -12.39), 'MA': (-48.76, -10.26, -41.80, -1.04),
            'MT': (-61.63, -18.04, -50.22, -7.35), 'MS': (-58.17, -24.07, -53.26, -17.17),
            'MG': (-51.05, -22.92, -39.86, -14.23), 'PA': (-58.90, -9.86, -46.06, 2.59),
            'PB': (-38.77, -8.30, -34.79, -6.02), 'PR': (-54.62, -26.72, -48.02, -22.52),
            'PE': (-41.36, -9.48, -34.81, -7.15), 'PI': (-45.99, -10.93, -40.37, -2.74),
            'RJ': (-44.89, -23.37, -40.96, -20.76), 'RN': (-38.58, -6.98, -34.97, -4.83),
            'RS': (-57.64, -33.75, -49.69, -27.08), 'RO': (-66.62, -13.69, -59.77, -7.97),
            'RR': (-64.82, 0.98, -58.88, 5.27), 'SC': (-53.84, -29.35, -48.56, -25.96),
            'SP': (-53.11, -25.31, -44.16, -19.78), 'SE': (-38.25, -11.57, -36.39, -9.51),
            'TO': (-50.73, -13.47, -45.73, -5.17)
        }
        
        geometrias = [box(*coords) for coords in bboxes.values()]
        return gpd.GeoDataFrame({
            'estado': list(bboxes.keys()),
            'nome': [ESTADOS_BRASIL[e] for e in bboxes.keys()],
            'geometry': geometrias
        }, crs='EPSG:4326')
    
    def plotar_base(self, ax=None, **kwargs) -> plt.Axes:
        """Plota mapa base."""
        if not self.carregado:
            self.carregar_malha()
        
        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 14))
        
        self.gdf_estados.boundary.plot(ax=ax, color='black', linewidth=0.5, **kwargs)
        return ax
    
    def mesclar_dados(self, df: pd.DataFrame, coluna_estado: str = 'estado') -> gpd.GeoDataFrame:
        """Mescla dados com geometrias."""
        if not self.carregado:
            self.carregar_malha()
        return self.gdf_estados.merge(df, left_on='estado', right_on=coluna_estado)


if __name__ == "__main__":
    mapa = MapaBaseBrasil()
    mapa.carregar_malha()
    print(f"Estados carregados: {len(mapa.gdf_estados)}")
