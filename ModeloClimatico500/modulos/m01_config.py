# -*- coding: utf-8 -*-
"""
Modelo Climático do Brasil - Módulo 01
Configurações globais e constantes do projeto

Autor: Luiz Tiago Wilcke
"""

import os
from typing import Dict, List

# ============================================================================
# CONFIGURAÇÕES DE DIRETÓRIOS
# ============================================================================

DIRETORIO_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRETORIO_DADOS_BRUTOS = os.path.join(DIRETORIO_RAIZ, "dados", "brutos")
DIRETORIO_DADOS_PROCESSADOS = os.path.join(DIRETORIO_RAIZ, "dados", "processados")
DIRETORIO_SAIDA_MAPAS = os.path.join(DIRETORIO_RAIZ, "saida", "mapas")
DIRETORIO_SAIDA_GRAFICOS = os.path.join(DIRETORIO_RAIZ, "saida", "graficos")
DIRETORIO_MODULOS_R = os.path.join(DIRETORIO_RAIZ, "modulos_r")

# ============================================================================
# ESTADOS DO BRASIL
# ============================================================================

ESTADOS_BRASIL: Dict[str, str] = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins"
}

SIGLAS_ESTADOS: List[str] = list(ESTADOS_BRASIL.keys())

# ============================================================================
# REGIÕES DO BRASIL
# ============================================================================

REGIOES_BRASIL: Dict[str, List[str]] = {
    "Norte": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"]
}

# ============================================================================
# CONSTANTES CLIMÁTICAS
# ============================================================================

# Período de análise
ANO_INICIO = 2000
ANO_FIM = 2025

# Limiares de classificação climática
LIMIAR_SECA_SPI = -1.0  # SPI abaixo deste valor indica seca
LIMIAR_SECA_SEVERA_SPI = -1.5
LIMIAR_SECA_EXTREMA_SPI = -2.0

LIMIAR_CHUVA_FORTE_SPI = 1.0  # SPI acima deste valor indica chuvas intensas
LIMIAR_CHUVA_MUITO_FORTE_SPI = 1.5
LIMIAR_CHUVA_EXTREMA_SPI = 2.0

# Temperatura de referência (graus Celsius)
TEMPERATURA_REFERENCIA_AQUECIMENTO = 18.0
TEMPERATURA_REFERENCIA_RESFRIAMENTO = 25.0

# ============================================================================
# CONFIGURAÇÕES DE API E FONTES DE DADOS
# ============================================================================

# INMET - Instituto Nacional de Meteorologia
URL_API_INMET = "https://apitempo.inmet.gov.br"
ESTACOES_AUTOMATICAS_INMET = "/estacoes/T"
DADOS_HISTORICOS_INMET = "/estacao/dados"

# IBGE - Instituto Brasileiro de Geografia e Estatística
URL_MALHA_IBGE = "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
URL_GEOJSON_ESTADOS = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"

# ANA - Agência Nacional de Águas
URL_API_ANA = "https://www.snirh.gov.br/hidroweb/rest/api"

# ============================================================================
# PARÂMETROS DE MODELOS ESTATÍSTICOS
# ============================================================================

# ARIMA padrão
ARIMA_P_MAXIMO = 5
ARIMA_D_MAXIMO = 2
ARIMA_Q_MAXIMO = 5

# SARIMA sazonalidade
SARIMA_PERIODO_SAZONAL = 12  # Mensal

# GARCH
GARCH_P = 1
GARCH_Q = 1

# Monte Carlo
NUMERO_SIMULACOES_MONTE_CARLO = 10000

# ============================================================================
# CONFIGURAÇÕES DE VISUALIZAÇÃO
# ============================================================================

# Paleta de cores para mapas
PALETA_PRECIPITACAO = "Blues"
PALETA_TEMPERATURA = "RdYlBu_r"
PALETA_SECA = "YlOrRd"
PALETA_VEGETACAO = "YlGn"

# Tamanho de figuras (polegadas)
TAMANHO_FIGURA_MAPA = (12, 14)
TAMANHO_FIGURA_GRAFICO = (12, 6)

# DPI para exportação
DPI_EXPORTACAO = 300

# ============================================================================
# FUNÇÕES AUXILIARES DE CONFIGURAÇÃO
# ============================================================================

def criar_diretorios() -> None:
    """Cria todos os diretórios necessários para o projeto."""
    diretorios = [
        DIRETORIO_DADOS_BRUTOS,
        DIRETORIO_DADOS_PROCESSADOS,
        DIRETORIO_SAIDA_MAPAS,
        DIRETORIO_SAIDA_GRAFICOS
    ]
    for diretorio in diretorios:
        os.makedirs(diretorio, exist_ok=True)


def obter_estados_regiao(regiao: str) -> List[str]:
    """Retorna lista de siglas dos estados de uma região."""
    return REGIOES_BRASIL.get(regiao, [])


def obter_nome_estado(sigla: str) -> str:
    """Retorna o nome completo do estado a partir da sigla."""
    return ESTADOS_BRASIL.get(sigla, "Desconhecido")


if __name__ == "__main__":
    criar_diretorios()
    print("Diretórios criados com sucesso!")
    print(f"Estados: {len(SIGLAS_ESTADOS)}")
    print(f"Regiões: {list(REGIOES_BRASIL.keys())}")
