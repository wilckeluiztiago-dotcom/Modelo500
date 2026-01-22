# ============================================================================
# Modelo Climático do Brasil - Módulo 11
# Estatística Descritiva em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

# Função para estatísticas descritivas completas
calcular_estatisticas_descritivas <- function(dados, variavel) {
  resumo <- list(
    n = length(dados[[variavel]]),
    media = mean(dados[[variavel]], na.rm = TRUE),
    mediana = median(dados[[variavel]], na.rm = TRUE),
    desvio_padrao = sd(dados[[variavel]], na.rm = TRUE),
    variancia = var(dados[[variavel]], na.rm = TRUE),
    minimo = min(dados[[variavel]], na.rm = TRUE),
    maximo = max(dados[[variavel]], na.rm = TRUE),
    amplitude = max(dados[[variavel]], na.rm = TRUE) - min(dados[[variavel]], na.rm = TRUE),
    q1 = quantile(dados[[variavel]], 0.25, na.rm = TRUE),
    q3 = quantile(dados[[variavel]], 0.75, na.rm = TRUE),
    iqr = IQR(dados[[variavel]], na.rm = TRUE),
    assimetria = moments::skewness(dados[[variavel]], na.rm = TRUE),
    curtose = moments::kurtosis(dados[[variavel]], na.rm = TRUE),
    coef_variacao = sd(dados[[variavel]], na.rm = TRUE) / mean(dados[[variavel]], na.rm = TRUE) * 100
  )
  return(resumo)
}

# Estatísticas por estado
calcular_estatisticas_por_estado <- function(dados, variavel, col_estado = "estado") {
  library(dplyr)
  
  resultado <- dados %>%
    group_by(!!sym(col_estado)) %>%
    summarise(
      n = n(),
      media = mean(!!sym(variavel), na.rm = TRUE),
      mediana = median(!!sym(variavel), na.rm = TRUE),
      desvio_padrao = sd(!!sym(variavel), na.rm = TRUE),
      minimo = min(!!sym(variavel), na.rm = TRUE),
      maximo = max(!!sym(variavel), na.rm = TRUE),
      q1 = quantile(!!sym(variavel), 0.25, na.rm = TRUE),
      q3 = quantile(!!sym(variavel), 0.75, na.rm = TRUE)
    )
  
  return(resultado)
}

# Tabela de frequência
criar_tabela_frequencia <- function(dados, variavel, n_classes = 10) {
  valores <- dados[[variavel]]
  valores <- valores[!is.na(valores)]
  
  breaks <- seq(min(valores), max(valores), length.out = n_classes + 1)
  classes <- cut(valores, breaks, include.lowest = TRUE)
  
  tabela <- table(classes)
  freq_rel <- prop.table(tabela) * 100
  freq_acum <- cumsum(freq_rel)
  
  resultado <- data.frame(
    classe = names(tabela),
    frequencia = as.numeric(tabela),
    frequencia_relativa = as.numeric(freq_rel),
    frequencia_acumulada = as.numeric(freq_acum)
  )
  
  return(resultado)
}

# Teste de normalidade
testar_normalidade <- function(dados, variavel) {
  valores <- dados[[variavel]]
  valores <- valores[!is.na(valores)]
  
  # Limitar para teste de Shapiro-Wilk (máx 5000)
  if (length(valores) > 5000) {
    valores <- sample(valores, 5000)
  }
  
  shapiro <- shapiro.test(valores)
  
  return(list(
    teste = "Shapiro-Wilk",
    estatistica = shapiro$statistic,
    p_valor = shapiro$p.value,
    normal = shapiro$p.value > 0.05
  ))
}

# Correlação entre variáveis
calcular_correlacoes <- function(dados, variaveis) {
  dados_num <- dados[, variaveis]
  
  cor_pearson <- cor(dados_num, use = "pairwise.complete.obs", method = "pearson")
  cor_spearman <- cor(dados_num, use = "pairwise.complete.obs", method = "spearman")
  
  return(list(
    pearson = cor_pearson,
    spearman = cor_spearman
  ))
}

cat("Módulo 11 - Estatística Descritiva carregado\n")
