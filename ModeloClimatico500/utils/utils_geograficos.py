# -*- coding: utf-8 -*-
"""Utilitários geográficos. Autor: Luiz Tiago Wilcke"""

import numpy as np
from typing import Dict, Tuple

# Coordenadas aproximadas das capitais
CAPITAIS_COORDS = {
    'AC': (-9.97, -67.81), 'AL': (-9.66, -35.74), 'AP': (0.03, -51.05),
    'AM': (-3.12, -60.02), 'BA': (-12.97, -38.50), 'CE': (-3.72, -38.54),
    'DF': (-15.79, -47.88), 'ES': (-20.32, -40.34), 'GO': (-16.68, -49.25),
    'MA': (-2.53, -44.27), 'MT': (-15.60, -56.09), 'MS': (-20.44, -54.65),
    'MG': (-19.92, -43.94), 'PA': (-1.46, -48.50), 'PB': (-7.12, -34.86),
    'PR': (-25.43, -49.27), 'PE': (-8.05, -34.88), 'PI': (-5.09, -42.80),
    'RJ': (-22.91, -43.21), 'RN': (-5.80, -35.21), 'RS': (-30.03, -51.23),
    'RO': (-8.76, -63.90), 'RR': (2.82, -60.67), 'SC': (-27.60, -48.55),
    'SP': (-23.55, -46.64), 'SE': (-10.91, -37.07), 'TO': (-10.17, -48.33)
}


def distancia_haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula distância entre dois pontos em km (fórmula de Haversine)."""
    R = 6371  # Raio da Terra em km
    
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c


def obter_coordenadas_estado(estado: str) -> Tuple[float, float]:
    """Retorna coordenadas da capital do estado."""
    return CAPITAIS_COORDS.get(estado, (0, 0))


def calcular_centroide_regiao(estados: list) -> Tuple[float, float]:
    """Calcula centroide de uma região."""
    lats = [CAPITAIS_COORDS[e][0] for e in estados if e in CAPITAIS_COORDS]
    lons = [CAPITAIS_COORDS[e][1] for e in estados if e in CAPITAIS_COORDS]
    return np.mean(lats), np.mean(lons)


def estados_vizinhos(estado: str, raio_km: float = 1000) -> list:
    """Retorna estados dentro de um raio."""
    if estado not in CAPITAIS_COORDS:
        return []
    
    lat1, lon1 = CAPITAIS_COORDS[estado]
    vizinhos = []
    
    for outro_estado, (lat2, lon2) in CAPITAIS_COORDS.items():
        if outro_estado != estado:
            dist = distancia_haversine(lat1, lon1, lat2, lon2)
            if dist <= raio_km:
                vizinhos.append(outro_estado)
    
    return vizinhos
