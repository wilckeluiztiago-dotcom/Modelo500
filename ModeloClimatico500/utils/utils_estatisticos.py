# -*- coding: utf-8 -*-
"""Utilitários estatísticos. Autor: Luiz Tiago Wilcke"""

import numpy as np
from scipy import stats
from typing import Tuple, Dict


def calcular_estatisticas_basicas(dados: np.ndarray) -> Dict:
    """Calcula estatísticas descritivas básicas."""
    return {
        'n': len(dados),
        'media': np.nanmean(dados),
        'mediana': np.nanmedian(dados),
        'desvio_padrao': np.nanstd(dados),
        'variancia': np.nanvar(dados),
        'minimo': np.nanmin(dados),
        'maximo': np.nanmax(dados),
        'q1': np.nanpercentile(dados, 25),
        'q3': np.nanpercentile(dados, 75),
        'coef_variacao': np.nanstd(dados) / np.nanmean(dados) if np.nanmean(dados) != 0 else np.nan
    }


def calcular_zscore(dados: np.ndarray) -> np.ndarray:
    """Calcula Z-score."""
    return (dados - np.nanmean(dados)) / np.nanstd(dados)


def teste_shapiro(dados: np.ndarray) -> Tuple[float, float]:
    """Teste de normalidade Shapiro-Wilk."""
    dados_limpos = dados[~np.isnan(datos)][:5000]
    stat, p = stats.shapiro(dados_limpos)
    return stat, p


def calcular_correlacao(x: np.ndarray, y: np.ndarray) -> Dict:
    """Calcula correlações de Pearson e Spearman."""
    mask = ~(np.isnan(x) | np.isnan(y))
    x_clean, y_clean = x[mask], y[mask]
    
    pearson_r, pearson_p = stats.pearsonr(x_clean, y_clean)
    spearman_r, spearman_p = stats.spearmanr(x_clean, y_clean)
    
    return {
        'pearson_r': pearson_r, 'pearson_p': pearson_p,
        'spearman_r': spearman_r, 'spearman_p': spearman_p
    }


def teste_mann_kendall(dados: np.ndarray) -> Dict:
    """Teste de tendência Mann-Kendall."""
    n = len(dados)
    s = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            s += np.sign(dados[j] - dados[i])
    
    var_s = (n * (n - 1) * (2 * n + 5)) / 18
    z = (s - 1) / np.sqrt(var_s) if s > 0 else (s + 1) / np.sqrt(var_s) if s < 0 else 0
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    
    return {'s': s, 'z': z, 'p_valor': p, 'tendencia': 'crescente' if s > 0 and p < 0.05 else 'decrescente' if s < 0 and p < 0.05 else 'sem tendência'}
