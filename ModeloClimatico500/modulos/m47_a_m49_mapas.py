# -*- coding: utf-8 -*-
"""Módulos 47-49: Mapas temáticos. Autor: Luiz Tiago Wilcke"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from typing import Dict, Optional

try:
    import geopandas as gpd
    GEOPANDAS_DISPONIVEL = True
except ImportError:
    GEOPANDAS_DISPONIVEL = False

from .m01_config import DIRETORIO_SAIDA_MAPAS, PALETA_PRECIPITACAO, PALETA_TEMPERATURA, PALETA_SECA
from .m46_mapa_base import MapaBaseBrasil


# m47_mapa_precipitacao.py
class MapaPrecipitacao:
    """Mapas coropléticos de precipitação."""
    
    def __init__(self):
        self.mapa_base = MapaBaseBrasil()
        self.mapa_base.carregar_malha()
    
    def plotar_precipitacao_anual(self, df: pd.DataFrame, ano: int = None, salvar: bool = True) -> Optional[plt.Figure]:
        """Plota mapa de precipitação anual por estado."""
        if not GEOPANDAS_DISPONIVEL:
            return self._plotar_fallback(df, 'precipitacao_mm', 'Precipitação Anual (mm)')
        
        gdf = self.mapa_base.mesclar_dados(df)
        
        fig, ax = plt.subplots(figsize=(12, 14))
        gdf.plot(column='precipitacao_mm', ax=ax, cmap=PALETA_PRECIPITACAO, legend=True,
                 legend_kwds={'label': 'Precipitação (mm)', 'orientation': 'horizontal'})
        gdf.boundary.plot(ax=ax, color='black', linewidth=0.5)
        
        titulo = f'Precipitação Anual - Brasil {ano}' if ano else 'Precipitação Anual - Brasil'
        ax.set_title(titulo, fontsize=16, fontweight='bold')
        ax.set_axis_off()
        
        if salvar:
            caminho = os.path.join(DIRETORIO_SAIDA_MAPAS, f'mapa_precipitacao_{ano or "anual"}.png')
            os.makedirs(DIRETORIO_SAIDA_MAPAS, exist_ok=True)
            fig.savefig(caminho, dpi=300, bbox_inches='tight')
        
        return fig
    
    def _plotar_fallback(self, df, coluna, titulo):
        """Fallback quando geopandas não disponível."""
        fig, ax = plt.subplots(figsize=(10, 8))
        estados = df['estado'].values
        valores = df[coluna].values
        ax.barh(estados, valores)
        ax.set_xlabel(coluna)
        ax.set_title(titulo)
        return fig


# m48_mapa_temperatura.py
class MapaTemperatura:
    """Mapas de temperatura por estado."""
    
    def __init__(self):
        self.mapa_base = MapaBaseBrasil()
        self.mapa_base.carregar_malha()
    
    def plotar_temperatura_media(self, df: pd.DataFrame, salvar: bool = True) -> Optional[plt.Figure]:
        """Plota mapa de temperatura média."""
        if not GEOPANDAS_DISPONIVEL:
            return None
        
        gdf = self.mapa_base.mesclar_dados(df)
        
        fig, ax = plt.subplots(figsize=(12, 14))
        gdf.plot(column='temperatura_media', ax=ax, cmap=PALETA_TEMPERATURA, legend=True,
                 legend_kwds={'label': 'Temperatura (°C)', 'orientation': 'horizontal'})
        gdf.boundary.plot(ax=ax, color='black', linewidth=0.5)
        
        ax.set_title('Temperatura Média - Brasil', fontsize=16, fontweight='bold')
        ax.set_axis_off()
        
        if salvar:
            caminho = os.path.join(DIRETORIO_SAIDA_MAPAS, 'mapa_temperatura.png')
            os.makedirs(DIRETORIO_SAIDA_MAPAS, exist_ok=True)
            fig.savefig(caminho, dpi=300, bbox_inches='tight')
        
        return fig


# m49_mapa_seca.py
class MapaSeca:
    """Mapas de índices de seca."""
    
    def __init__(self):
        self.mapa_base = MapaBaseBrasil()
        self.mapa_base.carregar_malha()
    
    def plotar_spi(self, df: pd.DataFrame, periodo: str = '', salvar: bool = True) -> Optional[plt.Figure]:
        """Plota mapa de SPI."""
        if not GEOPANDAS_DISPONIVEL:
            return None
        
        gdf = self.mapa_base.mesclar_dados(df)
        
        # Escala divergente para SPI
        cmap = plt.cm.RdYlBu
        norm = mcolors.TwoSlopeNorm(vmin=-3, vcenter=0, vmax=3)
        
        fig, ax = plt.subplots(figsize=(12, 14))
        gdf.plot(column='spi', ax=ax, cmap=cmap, norm=norm, legend=True,
                 legend_kwds={'label': 'Índice SPI', 'orientation': 'horizontal'})
        gdf.boundary.plot(ax=ax, color='black', linewidth=0.5)
        
        ax.set_title(f'Índice Padronizado de Precipitação (SPI) {periodo}', fontsize=16, fontweight='bold')
        ax.set_axis_off()
        
        if salvar:
            caminho = os.path.join(DIRETORIO_SAIDA_MAPAS, f'mapa_spi_{periodo or "atual"}.png')
            os.makedirs(DIRETORIO_SAIDA_MAPAS, exist_ok=True)
            fig.savefig(caminho, dpi=300, bbox_inches='tight')
        
        return fig


if __name__ == "__main__":
    from .m01_config import SIGLAS_ESTADOS
    
    np.random.seed(42)
    df_precip = pd.DataFrame({
        'estado': SIGLAS_ESTADOS,
        'precipitacao_mm': np.random.uniform(500, 2500, 27)
    })
    
    mapa = MapaPrecipitacao()
    fig = mapa.plotar_precipitacao_anual(df_precip, 2024, salvar=False)
    if fig:
        plt.show()
