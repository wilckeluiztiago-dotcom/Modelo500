# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 28: Classes base para seca. Autor: Luiz Tiago Wilcke"""

import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
from typing import Dict, List


class ModeloSecaBase(ABC):
    """Classe abstrata para modelos de seca."""
    
    def __init__(self, nome: str):
        self.nome = nome
        self.parametros: Dict = {}
    
    @abstractmethod
    def calcular_indice(self, dados: pd.DataFrame) -> np.ndarray:
        pass
    
    @abstractmethod
    def classificar_severidade(self, indice: float) -> str:
        pass


class CaracterizadorSeca:
    """Caracteriza eventos de seca."""
    
    def __init__(self, limiar_seca: float = -1.0):
        self.limiar = limiar_seca
    
    def identificar_eventos(self, indice: np.ndarray, datas: pd.DatetimeIndex) -> List[Dict]:
        """Identifica e caracteriza eventos de seca."""
        eventos = []
        em_seca = False
        inicio_idx = 0
        
        for i, valor in enumerate(indice):
            if np.isnan(valor):
                continue
            if valor < self.limiar and not em_seca:
                em_seca = True
                inicio_idx = i
            elif valor >= self.limiar and em_seca:
                eventos.append({
                    'inicio': datas[inicio_idx],
                    'fim': datas[i-1],
                    'duracao': i - inicio_idx,
                    'intensidade_media': np.nanmean(indice[inicio_idx:i]),
                    'pico': np.nanmin(indice[inicio_idx:i]),
                    'magnitude': np.nansum(indice[inicio_idx:i])
                })
                em_seca = False
        return eventos
    
    def calcular_estatisticas_secas(self, eventos: List[Dict]) -> Dict:
        """Calcula estatísticas agregadas dos eventos."""
        if not eventos:
            return {'num_eventos': 0}
        duracoes = [e['duracao'] for e in eventos]
        intensidades = [e['intensidade_media'] for e in eventos]
        return {
            'num_eventos': len(eventos),
            'duracao_media': np.mean(duracoes),
            'duracao_max': np.max(duracoes),
            'intensidade_media': np.mean(intensidades)
        }


if __name__ == "__main__":
    np.random.seed(42)
    datas = pd.date_range('2010-01-01', periods=120, freq='MS')
    spi = np.random.normal(0, 1, 120)
    spi[30:42] = -1.5  # Simular seca
    
    caract = CaracterizadorSeca()
    eventos = caract.identificar_eventos(spi, datas)
    print(f"Eventos identificados: {len(eventos)}")
