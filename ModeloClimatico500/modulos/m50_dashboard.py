# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 50: Dashboard integrado. Autor: Luiz Tiago Wilcke"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Optional

from .m01_config import DIRETORIO_SAIDA_MAPAS, DIRETORIO_SAIDA_GRAFICOS, SIGLAS_ESTADOS


class DashboardClimatico:
    """Dashboard integrado com todos os mapas e gráficos."""
    
    def __init__(self):
        self.figuras: Dict[str, plt.Figure] = {}
        os.makedirs(DIRETORIO_SAIDA_MAPAS, exist_ok=True)
        os.makedirs(DIRETORIO_SAIDA_GRAFICOS, exist_ok=True)
    
    def criar_painel_resumo(self, dados: Dict[str, pd.DataFrame]) -> plt.Figure:
        """Cria painel resumo com 4 gráficos principais."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Painel Resumo Climático - Brasil', fontsize=18, fontweight='bold')
        
        # 1. Precipitação média por região
        if 'precipitacao' in dados:
            df = dados['precipitacao']
            df_regiao = df.groupby('regiao')['precipitacao_mm'].mean()
            axes[0, 0].bar(df_regiao.index, df_regiao.values, color='steelblue')
            axes[0, 0].set_title('Precipitação Média por Região')
            axes[0, 0].set_ylabel('Precipitação (mm)')
            axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Série temporal de temperatura
        if 'temperatura' in dados:
            df = dados['temperatura']
            if 'data' in df.columns:
                df_temp = df.groupby('data')['temperatura_media'].mean()
                axes[0, 1].plot(df_temp.index, df_temp.values, color='orangered')
                axes[0, 1].set_title('Temperatura Média Nacional')
                axes[0, 1].set_ylabel('Temperatura (°C)')
        
        # 3. Distribuição de SPI
        if 'spi' in dados:
            df = dados['spi']
            axes[1, 0].hist(df['spi'].dropna(), bins=30, color='forestgreen', edgecolor='black', alpha=0.7)
            axes[1, 0].axvline(x=0, color='red', linestyle='--', label='Normal')
            axes[1, 0].axvline(x=-1, color='orange', linestyle='--', label='Seca moderada')
            axes[1, 0].set_title('Distribuição do Índice SPI')
            axes[1, 0].set_xlabel('SPI')
            axes[1, 0].legend()
        
        # 4. Ranking de estados por precipitação
        if 'precipitacao' in dados:
            df = dados['precipitacao']
            df_estado = df.groupby('estado')['precipitacao_mm'].mean().sort_values(ascending=True)
            axes[1, 1].barh(df_estado.index, df_estado.values, color='teal')
            axes[1, 1].set_title('Precipitação por Estado')
            axes[1, 1].set_xlabel('Precipitação (mm)')
        
        plt.tight_layout()
        
        # Salvar
        caminho = os.path.join(DIRETORIO_SAIDA_GRAFICOS, 'painel_resumo.png')
        fig.savefig(caminho, dpi=300, bbox_inches='tight')
        self.figuras['painel_resumo'] = fig
        
        return fig
    
    def criar_serie_temporal_estado(self, df: pd.DataFrame, estado: str, variavel: str = 'precipitacao_mm') -> plt.Figure:
        """Cria gráfico de série temporal para um estado."""
        df_estado = df[df['estado'] == estado].sort_values('data')
        
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(df_estado['data'], df_estado[variavel], color='steelblue', linewidth=1)
        ax.fill_between(df_estado['data'], df_estado[variavel], alpha=0.3)
        
        ax.set_title(f'{variavel.replace("_", " ").title()} - {estado}', fontsize=14)
        ax.set_xlabel('Data')
        ax.set_ylabel(variavel.replace('_', ' ').title())
        
        plt.tight_layout()
        caminho = os.path.join(DIRETORIO_SAIDA_GRAFICOS, f'serie_{estado}_{variavel}.png')
        fig.savefig(caminho, dpi=300, bbox_inches='tight')
        
        return fig
    
    def criar_comparativo_regioes(self, df: pd.DataFrame, variavel: str) -> plt.Figure:
        """Cria boxplot comparativo entre regiões."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        regioes = df['regiao'].unique()
        dados_box = [df[df['regiao'] == r][variavel].dropna() for r in regioes]
        
        bp = ax.boxplot(dados_box, labels=regioes, patch_artist=True)
        cores = plt.cm.Set2(np.linspace(0, 1, len(regioes)))
        for patch, cor in zip(bp['boxes'], cores):
            patch.set_facecolor(cor)
        
        ax.set_title(f'Comparativo Regional: {variavel.replace("_", " ").title()}', fontsize=14)
        ax.set_ylabel(variavel.replace('_', ' ').title())
        
        plt.tight_layout()
        caminho = os.path.join(DIRETORIO_SAIDA_GRAFICOS, f'comparativo_{variavel}.png')
        fig.savefig(caminho, dpi=300, bbox_inches='tight')
        
        return fig
    
    def gerar_relatorio_completo(self, dados: Dict[str, pd.DataFrame]) -> List[str]:
        """Gera todos os gráficos do dashboard."""
        arquivos = []
        
        # Painel resumo
        self.criar_painel_resumo(dados)
        arquivos.append('painel_resumo.png')
        
        # Séries temporais por estado (amostra)
        if 'precipitacao' in dados:
            for estado in ['SP', 'BA', 'AM', 'RS']:
                try:
                    self.criar_serie_temporal_estado(dados['precipitacao'], estado)
                    arquivos.append(f'serie_{estado}_precipitacao_mm.png')
                except:
                    pass
        
        # Comparativo regional
        if 'precipitacao' in dados and 'regiao' in dados['precipitacao'].columns:
            self.criar_comparativo_regioes(dados['precipitacao'], 'precipitacao_mm')
            arquivos.append('comparativo_precipitacao_mm.png')
        
        return arquivos


if __name__ == "__main__":
    np.random.seed(42)
    
    # Dados sintéticos para teste
    n_meses = 120
    estados = SIGLAS_ESTADOS
    
    dados_precip = []
    for estado in estados:
        for i in range(n_meses):
            dados_precip.append({
                'data': pd.Timestamp('2015-01-01') + pd.DateOffset(months=i),
                'estado': estado,
                'regiao': 'Sudeste' if estado in ['SP', 'RJ', 'MG', 'ES'] else 'Outro',
                'precipitacao_mm': np.random.gamma(3, 30)
            })
    
    df_precip = pd.DataFrame(dados_precip)
    
    dashboard = DashboardClimatico()
    arquivos = dashboard.gerar_relatorio_completo({'precipitacao': df_precip})
    print(f"Gráficos gerados: {arquivos}")
