# ============================================================================
# Modelo Climático do Brasil - Módulo 12
# Análise de Séries Temporais em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(stats)
library(forecast)

# Criar objeto de série temporal
criar_serie_temporal <- function(dados, variavel, frequencia = 12, ano_inicio = 2000) {
  valores <- dados[[variavel]]
  serie <- ts(valores, frequency = frequencia, start = c(ano_inicio, 1))
  return(serie)
}

# Decomposição STL
decompor_serie <- function(serie) {
  if (!is.ts(serie)) {
    stop("Entrada deve ser objeto ts")
  }
  
  decomp <- stl(serie, s.window = "periodic")
  
  resultado <- list(
    tendencia = decomp$time.series[, "trend"],
    sazonal = decomp$time.series[, "seasonal"],
    residuo = decomp$time.series[, "remainder"],
    forca_sazonal = var(decomp$time.series[, "seasonal"]) / 
                    var(decomp$time.series[, "seasonal"] + decomp$time.series[, "remainder"])
  )
  
  return(resultado)
}

# Autocorrelação
calcular_acf_pacf <- function(serie, max_lag = 24) {
  acf_vals <- acf(serie, lag.max = max_lag, plot = FALSE)
  pacf_vals <- pacf(serie, lag.max = max_lag, plot = FALSE)
  
  return(list(
    acf = acf_vals$acf,
    pacf = pacf_vals$acf,
    lags = acf_vals$lag
  ))
}

# Teste de Ljung-Box para autocorrelação
testar_ljung_box <- function(serie, lags = c(6, 12, 24)) {
  resultados <- lapply(lags, function(lag) {
    teste <- Box.test(serie, lag = lag, type = "Ljung-Box")
    list(lag = lag, estatistica = teste$statistic, p_valor = teste$p.value)
  })
  return(resultados)
}

# Média móvel
calcular_media_movel <- function(serie, janela = 12) {
  ma <- stats::filter(serie, rep(1/janela, janela), sides = 2)
  return(ma)
}

# Detecção de tendência (Mann-Kendall)
testar_tendencia_mann_kendall <- function(serie) {
  n <- length(serie)
  s <- 0
  
  for (i in 1:(n-1)) {
    for (j in (i+1):n) {
      s <- s + sign(serie[j] - serie[i])
    }
  }
  
  var_s <- (n * (n - 1) * (2 * n + 5)) / 18
  
  if (s > 0) {
    z <- (s - 1) / sqrt(var_s)
  } else if (s < 0) {
    z <- (s + 1) / sqrt(var_s)
  } else {
    z <- 0
  }
  
  p_valor <- 2 * (1 - pnorm(abs(z)))
  
  return(list(
    s = s,
    z = z,
    p_valor = p_valor,
    tendencia = ifelse(p_valor < 0.05, ifelse(s > 0, "crescente", "decrescente"), "sem tendência")
  ))
}

cat("Módulo 12 - Séries Temporais carregado\n")
