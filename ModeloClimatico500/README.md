# 🌦️ Modelo Climático do Brasil

**Sistema Avançado de Análise Climática com Integração Python-R**

**Autor:** Luiz Tiago Wilcke

---

## 📋 Descrição

Sistema de modelagem climática para todos os 27 estados brasileiros, utilizando estatística avançada e integração Python-R. O modelo analisa precipitação, temperatura, secas e tendências climáticas.

## 🏗️ Arquitetura

### 50 Módulos Organizados em Componentes

| Componente | Módulos | Descrição |
|------------|---------|-----------|
| Coleta de Dados | m01-m05 | INMET, INPE, IBGE, ANA |
| Processamento | m06-m10 | Limpeza, normalização, agregação |
| Análise R | m11-m20 | Estatística, ARIMA, GARCH, Bayesiano |
| Precipitação | m21-m27 | Gamma, Markov, SPI, El Niño |
| Seca | m28-m35 | PDSI, SPEI, vulnerabilidade |
| Temperatura | m36-m42 | Tendências, ondas de calor, balanço hídrico |
| Integração | m43-m45 | Ponte Python-R via rpy2 |
| Visualização | m46-m50 | Mapas coropléticos, dashboard |

---

## 📐 Modelos Estatísticos

### Índice Padronizado de Precipitação (SPI)

$$SPI = \frac{P - \mu}{\sigma}$$

Onde:
- $P$ = precipitação acumulada
- $\mu$ = média climatológica
- $\sigma$ = desvio padrão

### Modelo ARIMA para Séries Temporais

$$X_t = c + \sum_{i=1}^{p} \phi_i X_{t-i} + \sum_{j=1}^{q} \theta_j \varepsilon_{t-j} + \varepsilon_t$$

### Distribuição GEV para Extremos

$$F(x) = \exp\left[-\left(1 + \xi \frac{x-\mu}{\sigma}\right)^{-1/\xi}\right]$$

### Cadeia de Markov (Transição Seco/Úmido)

$$P = \begin{pmatrix} P_{SS} & P_{SU} \\ P_{US} & P_{UU} \end{pmatrix}$$

### Evapotranspiração de Thornthwaite

$$ETP = 16 \left(\frac{10 \cdot T}{I}\right)^a$$

---

## 🚀 Instalação

```bash
# Clonar repositório
cd ModeloClimatico500

# Instalar dependências Python
pip install -r requirements.txt

# Instalar pacotes R necessários
Rscript -e "install.packages(c('forecast', 'tseries', 'spdep', 'extRemes', 'rugarch'))"
```

## ▶️ Execução

```bash
python main.py
```

## 📊 Saídas

- `saida/mapas/` - Mapas coropléticos do Brasil
- `saida/graficos/` - Gráficos de análise climática
- `dados/processados/` - Dados processados

## 📦 Estrutura

```
ModeloClimatico500/
├── main.py                 # Orquestrador principal
├── requirements.txt        # Dependências Python
├── modulos/               # 40 módulos Python
│   ├── m01_config.py
│   ├── m02_coleta_inmet.py
│   └── ...
├── modulos_r/             # 10 módulos R
│   ├── m11_estatistica_descritiva.R
│   └── ...
├── utils/                 # Utilitários
├── dados/                 # Dados brutos e processados
└── saida/                 # Mapas e gráficos
```

---

## 📄 Licença

MIT License

**© 2026 Luiz Tiago Wilcke**
