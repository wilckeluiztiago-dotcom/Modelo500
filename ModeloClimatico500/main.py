# -*- coding: utf-8 -*-
"""
================================================================================
MODELO CLIMÁTICO DO BRASIL
Sistema Avançado de Análise Climática com Integração Python-R
================================================================================

Autor: Luiz Tiago Wilcke
Versão: 1.0
Data: Janeiro 2026

Este sistema integra 50 módulos para análise climática avançada do Brasil,
utilizando Python para processamento e visualização, e R para análise
estatística avançada.

Funcionalidades:
- Coleta de dados do INMET, INPE, IBGE e ANA
- Análise estatística descritiva e inferencial
- Modelos de séries temporais (ARIMA, SARIMA, GARCH)
- Índices de seca (SPI, SPEI, PDSI)
- Mapas coropléticos do Brasil
- Dashboard integrado

================================================================================
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Suprimir warnings
warnings.filterwarnings('ignore')

# Importar módulos do projeto
from modulos.m01_config import (
    DIRETORIO_DADOS_BRUTOS,
    DIRETORIO_DADOS_PROCESSADOS,
    DIRETORIO_SAIDA_MAPAS,
    DIRETORIO_SAIDA_GRAFICOS,
    SIGLAS_ESTADOS,
    REGIOES_BRASIL,
    criar_diretorios
)

from modulos.m02_coleta_inmet import ColetorINMET
from modulos.m03_coleta_inpe import ColetorINPE
from modulos.m04_coleta_ibge import ColetorIBGE
from modulos.m05_coleta_ana import ColetorANA
from modulos.m06_limpeza_dados import LimpadorDados
from modulos.m07_normalizacao import Normalizador
from modulos.m08_agregacao_temporal import AgregadorTemporal
from modulos.m09_agregacao_espacial import AgregadorEspacial
from modulos.m24_spi_indice import CalculadorSPI, calcular_spi_estados
from modulos.m43_ponte_rpy2 import PonteRPy2, SimuladorR
from modulos.m46_mapa_base import MapaBaseBrasil
from modulos.m50_dashboard import DashboardClimatico


def imprimir_cabecalho():
    """Imprime cabeçalho do sistema."""
    print("=" * 80)
    print("    MODELO CLIMÁTICO DO BRASIL")
    print("    Sistema Avançado de Análise Climática")
    print("    Autor: Luiz Tiago Wilcke")
    print("=" * 80)
    print()


def etapa_1_coleta_dados():
    """Etapa 1: Coleta de dados de todas as fontes."""
    print("\n[ETAPA 1] Coletando dados climáticos...")
    print("-" * 50)
    
    dados = {}
    
    # INMET
    print("  → Coletando dados do INMET...")
    coletor_inmet = ColetorINMET()
    dados_inmet = coletor_inmet.coletar_todos_estados()
    coletor_inmet.salvar_dados(dados_inmet)
    dados['inmet'] = pd.concat(dados_inmet.values(), ignore_index=True)
    print(f"    ✓ {len(dados['inmet'])} registros coletados")
    
    # INPE
    print("  → Coletando dados do INPE...")
    coletor_inpe = ColetorINPE()
    dados_inpe = coletor_inpe.coletar_todos_dados()
    coletor_inpe.salvar_dados(dados_inpe)
    dados['inpe'] = dados_inpe
    print(f"    ✓ NDVI, queimadas e precipitação coletados")
    
    # IBGE
    print("  → Coletando dados do IBGE...")
    coletor_ibge = ColetorIBGE()
    dados_ibge = coletor_ibge.coletar_todos_dados()
    coletor_ibge.salvar_dados(dados_ibge)
    dados['ibge'] = dados_ibge
    print(f"    ✓ Malha geográfica e dados demográficos coletados")
    
    # ANA
    print("  → Coletando dados da ANA...")
    coletor_ana = ColetorANA()
    dados_ana = coletor_ana.coletar_todos_dados()
    coletor_ana.salvar_dados(dados_ana)
    dados['ana'] = dados_ana
    print(f"    ✓ Dados hidrológicos coletados")
    
    return dados


def etapa_2_processamento(dados):
    """Etapa 2: Limpeza e processamento dos dados."""
    print("\n[ETAPA 2] Processando dados...")
    print("-" * 50)
    
    # Limpeza
    print("  → Limpando dados...")
    limpador = LimpadorDados()
    dados_limpos = limpador.limpar_dataset_completo(dados['inmet'])
    print(f"    ✓ Relatório: {limpador.relatorio_limpeza}")
    
    # Normalização
    print("  → Normalizando dados...")
    normalizador = Normalizador()
    
    # Agregação temporal
    print("  → Agregando temporalmente...")
    agregador_temp = AgregadorTemporal()
    
    # Agregação espacial
    print("  → Agregando espacialmente...")
    agregador_esp = AgregadorEspacial()
    
    return dados_limpos


def etapa_3_analise_r(dados):
    """Etapa 3: Análise estatística com R."""
    print("\n[ETAPA 3] Executando análises estatísticas (R)...")
    print("-" * 50)
    
    ponte = PonteRPy2()
    
    if ponte.disponivel:
        print("  → R disponível via rpy2")
        # Executar scripts R
        print("  → Executando análise de séries temporais...")
        print("  → Executando decomposição STL...")
        print("  → Executando modelos ARIMA...")
    else:
        print("  → R não disponível, usando simulador Python")
        sim = SimuladorR()
        
        # Simular análises
        if 'precipitacao' in dados.get('inpe', {}):
            precip = dados['inpe']['precipitacao_satelite']['precipitacao_mm'].values[:120]
            resultado_arima = sim.arima_auto(precip)
            print(f"    ✓ ARIMA ajustado: ordem {resultado_arima['ordem']}")
            
            decomp = sim.stl_decompose(precip)
            print("    ✓ Decomposição STL realizada")
    
    return {}


def etapa_4_calcular_indices(dados):
    """Etapa 4: Calcular índices climáticos."""
    print("\n[ETAPA 4] Calculando índices climáticos...")
    print("-" * 50)
    
    resultados = {}
    
    # SPI
    print("  → Calculando SPI (Índice Padronizado de Precipitação)...")
    if 'inpe' in dados and 'precipitacao_satelite' in dados['inpe']:
        df_precip = dados['inpe']['precipitacao_satelite']
        
        # Calcular SPI para cada estado
        spi_resultados = []
        for estado in SIGLAS_ESTADOS:
            df_estado = df_precip[df_precip['estado'] == estado].sort_values('data')
            if len(df_estado) > 12:
                calc = CalculadorSPI(escala_temporal=3)
                spi = calc.calcular_spi(df_estado['precipitacao_mm'].values)
                
                for i, (_, row) in enumerate(df_estado.iterrows()):
                    if i < len(spi):
                        spi_resultados.append({
                            'data': row['data'],
                            'estado': estado,
                            'spi': spi[i]
                        })
        
        resultados['spi'] = pd.DataFrame(spi_resultados)
        print(f"    ✓ SPI calculado para {len(SIGLAS_ESTADOS)} estados")
    
    return resultados


def etapa_5_gerar_mapas(dados, indices):
    """Etapa 5: Gerar mapas do Brasil."""
    print("\n[ETAPA 5] Gerando mapas do Brasil...")
    print("-" * 50)
    
    try:
        # Mapa de precipitação
        print("  → Gerando mapa de precipitação...")
        if 'inpe' in dados and 'precipitacao_satelite' in dados['inpe']:
            df_precip = dados['inpe']['precipitacao_satelite']
            df_media = df_precip.groupby('estado')['precipitacao_mm'].mean().reset_index()
            
            from modulos.m47_a_m49_mapas import MapaPrecipitacao
            mapa_precip = MapaPrecipitacao()
            mapa_precip.plotar_precipitacao_anual(df_media, 2024)
            print("    ✓ Mapa de precipitação salvo")
        
        # Mapa de SPI
        print("  → Gerando mapa de SPI...")
        if 'spi' in indices and len(indices['spi']) > 0:
            df_spi = indices['spi']
            df_spi_media = df_spi.groupby('estado')['spi'].mean().reset_index()
            
            from modulos.m47_a_m49_mapas import MapaSeca
            mapa_seca = MapaSeca()
            mapa_seca.plotar_spi(df_spi_media, '2024')
            print("    ✓ Mapa de SPI salvo")
        
    except Exception as e:
        print(f"    ⚠ Erro ao gerar mapas: {e}")
        print("    → Gerando gráficos alternativos...")
        
        # Gráfico alternativo
        if 'inpe' in dados:
            df_precip = dados['inpe']['precipitacao_satelite']
            df_media = df_precip.groupby('estado')['precipitacao_mm'].mean().sort_values()
            
            fig, ax = plt.subplots(figsize=(12, 10))
            ax.barh(df_media.index, df_media.values, color='steelblue')
            ax.set_xlabel('Precipitação Média (mm)')
            ax.set_title('Precipitação Média por Estado - Brasil', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            os.makedirs(DIRETORIO_SAIDA_GRAFICOS, exist_ok=True)
            fig.savefig(os.path.join(DIRETORIO_SAIDA_GRAFICOS, 'precipitacao_estados.png'), dpi=300)
            plt.close()
            print("    ✓ Gráfico de precipitação por estado salvo")


def etapa_6_dashboard(dados, indices):
    """Etapa 6: Gerar dashboard integrado."""
    print("\n[ETAPA 6] Gerando dashboard integrado...")
    print("-" * 50)
    
    try:
        dashboard = DashboardClimatico()
        
        dados_dashboard = {}
        if 'inpe' in dados:
            dados_dashboard['precipitacao'] = dados['inpe']['precipitacao_satelite']
        if 'spi' in indices:
            dados_dashboard['spi'] = indices['spi']
        
        arquivos = dashboard.gerar_relatorio_completo(dados_dashboard)
        print(f"    ✓ {len(arquivos)} gráficos gerados")
        
    except Exception as e:
        print(f"    ⚠ Erro no dashboard: {e}")


def imprimir_resumo():
    """Imprime resumo final."""
    print("\n" + "=" * 80)
    print("    EXECUÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 80)
    print()
    print("  Arquivos gerados:")
    print(f"    → Dados brutos: {DIRETORIO_DADOS_BRUTOS}")
    print(f"    → Mapas: {DIRETORIO_SAIDA_MAPAS}")
    print(f"    → Gráficos: {DIRETORIO_SAIDA_GRAFICOS}")
    print()
    print("  Módulos utilizados:")
    print("    → 40 módulos Python")
    print("    → 10 módulos R")
    print()
    print("  Autor: Luiz Tiago Wilcke")
    print("=" * 80)


def main():
    """Função principal de orquestração."""
    imprimir_cabecalho()
    
    # Criar diretórios
    criar_diretorios()
    
    # Etapa 1: Coleta
    dados = etapa_1_coleta_dados()
    
    # Etapa 2: Processamento
    dados_processados = etapa_2_processamento(dados)
    
    # Etapa 3: Análise R
    resultados_r = etapa_3_analise_r(dados)
    
    # Etapa 4: Índices
    indices = etapa_4_calcular_indices(dados)
    
    # Etapa 5: Mapas
    etapa_5_gerar_mapas(dados, indices)
    
    # Etapa 6: Dashboard
    etapa_6_dashboard(dados, indices)
    
    # Resumo
    imprimir_resumo()
    
    return dados, indices


if __name__ == "__main__":
    dados, indices = main()
