# ============================================================================
# Modelo Climático do Brasil - Módulo 14
# Decomposição STL em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

# Decomposição STL (Seasonal and Trend decomposition using Loess)
decompor_stl <- function(serie, s_window = "periodic", t_window = NULL) {
  if (!is.ts(serie)) {
    stop("Entrada deve ser objeto ts")
  }
  
  decomposicao <- stl(serie, s.window = s_window, t.window = t_window)
  
  tendencia <- decomposicao$time.series[, "trend"]
  sazonal <- decomposicao$time.series[, "seasonal"]
  residuo <- decomposicao$time.series[, "remainder"]
  
  # Calcular força da sazonalidade
  forca_sazonal <- 1 - (var(residuo) / var(sazonal + residuo))
  forca_tendencia <- 1 - (var(residuo) / var(tendencia + residuo))
  
  return(list(
    tendencia = tendencia,
    sazonal = sazonal,
    residuo = residuo,
    forca_sazonal = max(0, forca_sazonal),
    forca_tendencia = max(0, forca_tendencia),
    decomposicao = decomposicao
  ))
}

# Extrair padrão sazonal médio
extrair_padrao_sazonal <- function(decomposicao, frequencia = 12) {
  sazonal <- decomposicao$sazonal
  n_ciclos <- length(sazonal) / frequencia
  
  padrao <- numeric(frequencia)
  for (i in 1:frequencia) {
    indices <- seq(i, length(sazonal), by = frequencia)
    padrao[i] <- mean(sazonal[indices])
  }
  
  return(padrao)
}

# Dessazonalizar série
dessazonalizar <- function(serie, decomposicao) {
  dessazonalizada <- serie - decomposicao$sazonal
  return(dessazonalizada)
}

# Análise de componentes
analisar_componentes <- function(decomposicao) {
  var_total <- var(decomposicao$tendencia + decomposicao$sazonal + decomposicao$residuo)
  
  return(list(
    var_tendencia = var(decomposicao$tendencia) / var_total * 100,
    var_sazonal = var(decomposicao$sazonal) / var_total * 100,
    var_residuo = var(decomposicao$residuo) / var_total * 100
  ))
}

cat("Módulo 14 - Decomposição STL carregado\n")
