# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 26: Curvas IDF. Autor: Luiz Tiago Wilcke"""

import numpy as np
from scipy import stats
from typing import Dict, Tuple


class CurvasIDF:
    """Curvas Intensidade-Duração-Frequência para chuvas extremas."""
    
    def __init__(self):
        self.parametros: Dict = {}
    
    def ajustar_gumbel(self, maximos_anuais: np.ndarray) -> Tuple[float, float]:
        """Ajusta distribuição de Gumbel aos máximos anuais."""
        loc, scale = stats.gumbel_r.fit(maximos_anuais)
        return loc, scale
    
    def calcular_intensidade(self, loc: float, scale: float, periodo_retorno: float) -> float:
        """Calcula intensidade para período de retorno dado."""
        p = 1 - 1/periodo_retorno
        return stats.gumbel_r.ppf(p, loc=loc, scale=scale)
    
    def gerar_curva_idf(self, maximos_por_duracao: Dict[int, np.ndarray], periodos_retorno: list = [2, 5, 10, 25, 50, 100]) -> Dict:
        """Gera curvas IDF completas."""
        resultados = {}
        for duracao, maximos in maximos_por_duracao.items():
            loc, scale = self.ajustar_gumbel(maximos)
            self.parametros[duracao] = {'loc': loc, 'scale': scale}
            
            intensidades = {}
            for T in periodos_retorno:
                intensidades[T] = self.calcular_intensidade(loc, scale, T)
            resultados[duracao] = intensidades
        return resultados


def simular_maximos_anuais(n_anos: int = 30, duracoes_min: list = [5, 10, 30, 60, 120]) -> Dict:
    """Simula máximos anuais para diferentes durações."""
    maximos = {}
    for duracao in duracoes_min:
        # Intensidade diminui com duração
        fator = 60 / (duracao + 10)
        maximos[duracao] = np.random.gumbel(loc=40*fator, scale=10*fator, size=n_anos)
    return maximos


if __name__ == "__main__":
    np.random.seed(42)
    maximos = simular_maximos_anuais()
    idf = CurvasIDF()
    curvas = idf.gerar_curva_idf(maximos)
    print("Intensidade (mm/h) para duração 60min:")
    print(curvas[60])
