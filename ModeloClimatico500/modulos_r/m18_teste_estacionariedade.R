# ============================================================================
# Modelo Climático do Brasil - Módulo 18
# Testes de Estacionariedade em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(tseries)
library(urca)

# Teste ADF (Augmented Dickey-Fuller)
testar_adf <- function(serie, tipo = "c") {
  # tipo: "nc" (sem constante), "c" (com constante), "ct" (constante + tendência)
  teste <- adf.test(serie, alternative = "stationary")
  
  return(list(
    teste = "ADF",
    estatistica = teste$statistic,
    p_valor = teste$p.value,
    lags_usados = teste$parameter,
    estacionaria = teste$p.value < 0.05,
    interpretacao = ifelse(teste$p.value < 0.05, "Série é estacionária", "Série não é estacionária")
  ))
}

# Teste KPSS
testar_kpss <- function(serie, tipo = "Level") {
  # tipo: "Level" (estacionariedade em nível), "Trend" (em torno de tendência)
  teste <- kpss.test(serie, null = tipo)
  
  return(list(
    teste = "KPSS",
    estatistica = teste$statistic,
    p_valor = teste$p.value,
    tipo = tipo,
    estacionaria = teste$p.value > 0.05,
    interpretacao = ifelse(teste$p.value > 0.05, "Série é estacionária", "Série não é estacionária")
  ))
}

# Teste Phillips-Perron
testar_pp <- function(serie) {
  teste <- pp.test(serie)
  
  return(list(
    teste = "Phillips-Perron",
    estatistica = teste$statistic,
    p_valor = teste$p.value,
    estacionaria = teste$p.value < 0.05
  ))
}

# Determinar ordem de diferenciação
determinar_diferencas <- function(serie, max_d = 2) {
  for (d in 0:max_d) {
    if (d == 0) {
      serie_diff <- serie
    } else {
      serie_diff <- diff(serie, differences = d)
    }
    
    adf_result <- testar_adf(serie_diff)
    
    if (adf_result$estacionaria) {
      return(list(
        ordem_diferenciacao = d,
        p_valor_final = adf_result$p_valor
      ))
    }
  }
  
  return(list(
    ordem_diferenciacao = max_d,
    p_valor_final = NA,
    aviso = "Máximo de diferenciações atingido sem estacionariedade"
  ))
}

# Bateria completa de testes
bateria_testes_estacionariedade <- function(serie) {
  adf <- testar_adf(serie)
  kpss <- testar_kpss(serie)
  pp <- testar_pp(serie)
  
  # Conclusão baseada nos três testes
  n_estacionaria <- sum(c(adf$estacionaria, kpss$estacionaria, pp$estacionaria))
  
  return(list(
    adf = adf,
    kpss = kpss,
    pp = pp,
    votos_estacionaria = n_estacionaria,
    conclusao = ifelse(n_estacionaria >= 2, "Provavelmente estacionária", "Provavelmente não estacionária")
  ))
}

cat("Módulo 18 - Testes de Estacionariedade carregado\n")
