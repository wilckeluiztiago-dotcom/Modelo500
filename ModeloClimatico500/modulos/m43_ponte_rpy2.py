# -*- coding: utf-8 -*-
"""Modelo Climático do Brasil - Módulo 43: Ponte Python-R via rpy2. Autor: Luiz Tiago Wilcke"""

import os
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

try:
    import rpy2.robjects as ro
    from rpy2.robjects import pandas2ri
    from rpy2.robjects.packages import importr
    pandas2ri.activate()
    RPY2_DISPONIVEL = True
except ImportError:
    RPY2_DISPONIVEL = False


class PonteRPy2:
    """Interface de integração Python-R via rpy2."""
    
    def __init__(self):
        self.disponivel = RPY2_DISPONIVEL
        self.r = ro.r if RPY2_DISPONIVEL else None
        self.pacotes_carregados = []
    
    def carregar_pacote(self, nome: str) -> bool:
        """Carrega pacote R."""
        if not self.disponivel:
            return False
        try:
            importr(nome)
            self.pacotes_carregados.append(nome)
            return True
        except:
            return False
    
    def executar_script(self, caminho_script: str) -> Any:
        """Executa script R."""
        if not self.disponivel:
            return None
        return self.r.source(caminho_script)
    
    def executar_codigo(self, codigo: str) -> Any:
        """Executa código R diretamente."""
        if not self.disponivel:
            return None
        return self.r(codigo)
    
    def df_para_r(self, df: pd.DataFrame) -> Any:
        """Converte DataFrame pandas para R."""
        if not self.disponivel:
            return None
        return pandas2ri.py2rpy(df)
    
    def r_para_df(self, r_obj: Any) -> pd.DataFrame:
        """Converte objeto R para DataFrame."""
        if not self.disponivel:
            return pd.DataFrame()
        return pandas2ri.rpy2py(r_obj)
    
    def chamar_funcao_r(self, funcao: str, *args, **kwargs) -> Any:
        """Chama função R com argumentos."""
        if not self.disponivel:
            return None
        r_func = self.r[funcao]
        return r_func(*args, **kwargs)


# Fallback quando rpy2 não disponível
class SimuladorR:
    """Simula funções R básicas quando rpy2 não disponível."""
    
    @staticmethod
    def arima_auto(serie: np.ndarray) -> Dict:
        from scipy import stats
        diff = np.diff(serie)
        return {'ordem': (1, 1, 1), 'aic': len(serie) * np.log(np.var(diff))}
    
    @staticmethod
    def stl_decompose(serie: np.ndarray, periodo: int = 12) -> Dict:
        n = len(serie)
        tendencia = pd.Series(serie).rolling(periodo, center=True).mean().values
        sazonal = np.tile(np.mean(serie.reshape(-1, periodo), axis=0), n // periodo + 1)[:n]
        residuo = serie - tendencia - sazonal
        return {'tendencia': tendencia, 'sazonal': sazonal, 'residuo': residuo}


if __name__ == "__main__":
    ponte = PonteRPy2()
    print(f"rpy2 disponível: {ponte.disponivel}")
    
    if not ponte.disponivel:
        sim = SimuladorR()
        serie = np.random.normal(0, 1, 120)
        print(sim.arima_auto(serie))
