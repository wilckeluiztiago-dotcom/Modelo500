# ============================================================================
# Modelo Climático do Brasil - Módulo 19
# Modelos GARCH para Volatilidade em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(rugarch)

# Ajustar GARCH(1,1)
ajustar_garch <- function(serie, p = 1, q = 1) {
  # Especificação do modelo
  # σ²_t = ω + α₁ε²_{t-1} + β₁σ²_{t-1}
  
  spec <- ugarchspec(
    variance.model = list(model = "sGARCH", garchOrder = c(p, q)),
    mean.model = list(armaOrder = c(0, 0), include.mean = TRUE),
    distribution.model = "norm"
  )
  
  modelo <- ugarchfit(spec = spec, data = serie, solver = "hybrid")
  
  coefs <- coef(modelo)
  
  return(list(
    modelo = modelo,
    omega = coefs["omega"],
    alpha = coefs["alpha1"],
    beta = coefs["beta1"],
    persistencia = coefs["alpha1"] + coefs["beta1"],
    volatilidade_longo_prazo = sqrt(coefs["omega"] / (1 - coefs["alpha1"] - coefs["beta1"])),
    aic = infocriteria(modelo)[1],
    bic = infocriteria(modelo)[2]
  ))
}

# Previsão de volatilidade
prever_volatilidade <- function(modelo_garch, horizonte = 12) {
  previsao <- ugarchforecast(modelo_garch$modelo, n.ahead = horizonte)
  
  return(list(
    volatilidade = as.numeric(sigma(previsao)),
    media = as.numeric(fitted(previsao))
  ))
}

# Extrair volatilidade condicional
extrair_volatilidade <- function(modelo_garch) {
  return(as.numeric(sigma(modelo_garch$modelo)))
}

# Ajustar EGARCH (assimétrico)
ajustar_egarch <- function(serie) {
  spec <- ugarchspec(
    variance.model = list(model = "eGARCH", garchOrder = c(1, 1)),
    mean.model = list(armaOrder = c(0, 0), include.mean = TRUE),
    distribution.model = "norm"
  )
  
  modelo <- ugarchfit(spec = spec, data = serie, solver = "hybrid")
  
  return(list(
    modelo = modelo,
    coeficientes = coef(modelo),
    assimetria = coef(modelo)["gamma1"]
  ))
}

# Comparar modelos GARCH
comparar_modelos_garch <- function(serie) {
  modelos <- list()
  
  # GARCH(1,1)
  modelos$garch11 <- ajustar_garch(serie, 1, 1)
  
  # GARCH(2,1)
  tryCatch({
    modelos$garch21 <- ajustar_garch(serie, 2, 1)
  }, error = function(e) NULL)
  
  # EGARCH
  tryCatch({
    modelos$egarch <- ajustar_egarch(serie)
  }, error = function(e) NULL)
  
  # Tabela de comparação
  comparacao <- data.frame(
    modelo = names(modelos),
    aic = sapply(modelos, function(m) m$aic %||% NA)
  )
  
  return(list(modelos = modelos, comparacao = comparacao))
}

cat("Módulo 19 - GARCH Volatilidade carregado\n")
