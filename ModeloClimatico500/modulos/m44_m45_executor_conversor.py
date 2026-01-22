# -*- coding: utf-8 -*-
"""Módulos 44-45: Executor R e conversor. Autor: Luiz Tiago Wilcke"""

import os
import subprocess
import tempfile
import numpy as np
import pandas as pd
from typing import Dict, Optional

from .m01_config import DIRETORIO_MODULOS_R


# m44_executor_r.py
class ExecutorR:
    """Executa scripts R a partir do Python."""
    
    def __init__(self):
        self.r_disponivel = self._verificar_r()
        self.diretorio_scripts = DIRETORIO_MODULOS_R
    
    def _verificar_r(self) -> bool:
        try:
            result = subprocess.run(['Rscript', '--version'], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def executar_script(self, nome_script: str, **parametros) -> Dict:
        """Executa script R e retorna resultados."""
        if not self.r_disponivel:
            return {'erro': 'R não disponível', 'sucesso': False}
        
        caminho = os.path.join(self.diretorio_scripts, nome_script)
        if not os.path.exists(caminho):
            return {'erro': f'Script não encontrado: {nome_script}', 'sucesso': False}
        
        try:
            result = subprocess.run(['Rscript', caminho], capture_output=True, text=True, timeout=300)
            return {'saida': result.stdout, 'erro': result.stderr, 'sucesso': result.returncode == 0}
        except subprocess.TimeoutExpired:
            return {'erro': 'Timeout', 'sucesso': False}
    
    def executar_codigo(self, codigo: str) -> Dict:
        """Executa código R inline."""
        if not self.r_disponivel:
            return {'erro': 'R não disponível', 'sucesso': False}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.R', delete=False) as f:
            f.write(codigo)
            temp_path = f.name
        
        try:
            result = subprocess.run(['Rscript', temp_path], capture_output=True, text=True, timeout=60)
            return {'saida': result.stdout, 'erro': result.stderr, 'sucesso': result.returncode == 0}
        finally:
            os.unlink(temp_path)


# m45_conversor_dados.py
class ConversorDados:
    """Converte dados entre Python e R."""
    
    @staticmethod
    def df_para_csv_r(df: pd.DataFrame, caminho: str) -> str:
        """Salva DataFrame como CSV para R."""
        df.to_csv(caminho, index=False)
        return caminho
    
    @staticmethod
    def csv_para_df(caminho: str) -> pd.DataFrame:
        """Carrega CSV gerado pelo R."""
        return pd.read_csv(caminho)
    
    @staticmethod
    def gerar_codigo_r_leitura(caminho_csv: str, nome_var: str = 'dados') -> str:
        """Gera código R para ler CSV."""
        return f'{nome_var} <- read.csv("{caminho_csv}")'
    
    @staticmethod
    def serie_para_ts_r(valores: np.ndarray, frequencia: int = 12, ano_inicio: int = 2000) -> str:
        """Gera código R para criar série temporal."""
        valores_str = ', '.join(map(str, valores.tolist()))
        return f'ts(c({valores_str}), frequency = {frequencia}, start = c({ano_inicio}, 1))'


if __name__ == "__main__":
    executor = ExecutorR()
    print(f"R disponível: {executor.r_disponivel}")
    
    if executor.r_disponivel:
        result = executor.executar_codigo('print("Hello from R!")')
        print(result)
