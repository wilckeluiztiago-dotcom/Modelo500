# ============================================================================
# Modelo Climático do Brasil - Módulo 13
# Modelos ARIMA e SARIMA em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(forecast)

# Ajustar modelo ARIMA automático
ajustar_arima_auto <- function(serie, max_p = 5, max_d = 2, max_q = 5) {
  modelo <- auto.arima(
    serie,
    max.p = max_p,
    max.d = max_d,
    max.q = max_q,
    seasonal = FALSE,
    stepwise = TRUE,
    trace = FALSE
  )
  
  resultado <- list(
    modelo = modelo,
    ordem = arimaorder(modelo),
    aic = AIC(modelo),
    bic = BIC(modelo),
    coeficientes = coef(modelo),
    residuos = residuals(modelo)
  )
  
  return(resultado)
}

# Ajustar SARIMA para dados sazonais
ajustar_sarima <- function(serie, periodo_sazonal = 12) {
  modelo <- auto.arima(
    serie,
    seasonal = TRUE,
    D = 1,
    max.P = 2,
    max.Q = 2,
    stepwise = TRUE,
    trace = FALSE
  )
  
  return(list(
    modelo = modelo,
    ordem = arimaorder(modelo),
    aic = AIC(modelo),
    bic = BIC(modelo)
  ))
}

# Previsão com modelo ARIMA
prever_arima <- function(modelo, horizonte = 12, nivel_confianca = 0.95) {
  previsao <- forecast(modelo$modelo, h = horizonte, level = nivel_confianca * 100)
  
  return(list(
    valores = as.numeric(previsao$mean),
    limite_inferior = as.numeric(previsao$lower),
    limite_superior = as.numeric(previsao$upper)
  ))
}

# Diagnóstico de resíduos
diagnosticar_residuos <- function(modelo) {
  residuos <- residuals(modelo$modelo)
  
  # Teste de normalidade
  shapiro <- shapiro.test(residuos[1:min(5000, length(residuos))])
  
  # Teste de Ljung-Box
  ljung <- Box.test(residuos, lag = 12, type = "Ljung-Box")
  
  return(list(
    media_residuos = mean(residuos),
    desvio_residuos = sd(residuos),
    shapiro_p = shapiro$p.value,
    ljung_box_p = ljung$p.value,
    residuos_normais = shapiro$p.value > 0.05,
    residuos_brancos = ljung$p.value > 0.05
  ))
}

# Cross-validation para séries temporais
validar_cruzado_ts <- function(serie, modelo_func, n_folds = 5) {
  n <- length(serie)
  tamanho_fold <- floor(n / n_folds)
  
  erros <- numeric(n_folds - 1)
  
  for (i in 2:n_folds) {
    treino <- serie[1:((i-1) * tamanho_fold)]
    teste <- serie[((i-1) * tamanho_fold + 1):(i * tamanho_fold)]
    
    modelo <- modelo_func(treino)
    previsao <- forecast(modelo$modelo, h = length(teste))
    
    erros[i-1] <- mean((as.numeric(teste) - as.numeric(previsao$mean))^2)
  }
  
  return(list(
    mse_medio = mean(erros),
    rmse_medio = sqrt(mean(erros)),
    erros_folds = erros
  ))
}

cat("Módulo 13 - ARIMA/SARIMA carregado\n")
