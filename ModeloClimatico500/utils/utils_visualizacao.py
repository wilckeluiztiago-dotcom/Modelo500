# -*- coding: utf-8 -*-
"""Utilitários de visualização. Autor: Luiz Tiago Wilcke"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Tuple


def configurar_estilo_graficos():
    """Configura estilo padrão dos gráficos."""
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams['figure.figsize'] = (12, 6)
    plt.rcParams['font.size'] = 11
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 12


def criar_paleta_cores(n: int, cmap: str = 'viridis') -> List:
    """Cria paleta de n cores."""
    cm = plt.cm.get_cmap(cmap)
    return [cm(i / n) for i in range(n)]


def salvar_figura(fig: plt.Figure, caminho: str, dpi: int = 300):
    """Salva figura com configurações padrão."""
    fig.savefig(caminho, dpi=dpi, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def plotar_serie_temporal(datas, valores, titulo: str, ylabel: str, cor: str = 'steelblue') -> plt.Figure:
    """Plota série temporal simples."""
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(datas, valores, color=cor, linewidth=1.5)
    ax.fill_between(datas, valores, alpha=0.3, color=cor)
    ax.set_title(titulo, fontsize=14, fontweight='bold')
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plotar_histograma(dados: np.ndarray, titulo: str, xlabel: str, bins: int = 30) -> plt.Figure:
    """Plota histograma."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(dados, bins=bins, color='steelblue', edgecolor='black', alpha=0.7)
    ax.axvline(np.mean(dados), color='red', linestyle='--', label=f'Média: {np.mean(dados):.2f}')
    ax.set_title(titulo, fontsize=14, fontweight='bold')
    ax.set_xlabel(xlabel)
    ax.set_ylabel('Frequência')
    ax.legend()
    plt.tight_layout()
    return fig


def plotar_boxplot_comparativo(dados_dict: dict, titulo: str, ylabel: str) -> plt.Figure:
    """Plota boxplot comparativo."""
    fig, ax = plt.subplots(figsize=(12, 6))
    labels = list(dados_dict.keys())
    dados = [dados_dict[k] for k in labels]
    
    bp = ax.boxplot(dados, labels=labels, patch_artist=True)
    cores = criar_paleta_cores(len(labels), 'Set2')
    for patch, cor in zip(bp['boxes'], cores):
        patch.set_facecolor(cor)
    
    ax.set_title(titulo, fontsize=14, fontweight='bold')
    ax.set_ylabel(ylabel)
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    return fig
