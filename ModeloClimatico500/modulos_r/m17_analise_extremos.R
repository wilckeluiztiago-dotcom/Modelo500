# ============================================================================
# Modelo Climático do Brasil - Módulo 17
# Análise de Valores Extremos em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(extRemes)

# Ajustar distribuição GEV (Generalized Extreme Value)
ajustar_gev <- function(maximos_anuais) {
  # GEV: F(x) = exp(-(1 + ξ(x-μ)/σ)^(-1/ξ))
  modelo <- fevd(maximos_anuais, type = "GEV")
  
  params <- modelo$results$par
  
  return(list(
    modelo = modelo,
    locacao = params["location"],  # μ
    escala = params["scale"],       # σ
    forma = params["shape"],        # ξ
    tipo = ifelse(params["shape"] > 0, "Fréchet",
                  ifelse(params["shape"] < 0, "Weibull", "Gumbel"))
  ))
}

# Ajustar distribuição GPD (Generalized Pareto)
ajustar_gpd <- function(excessos, limiar) {
  dados_acima <- excessos[excessos > limiar] - limiar
  modelo <- fevd(dados_acima, type = "GP", threshold = 0)
  
  return(list(
    modelo = modelo,
    escala = modelo$results$par["scale"],
    forma = modelo$results$par["shape"],
    limiar = limiar,
    n_excessos = length(dados_acima)
  ))
}

# Calcular níveis de retorno
calcular_nivel_retorno <- function(modelo_gev, periodos_retorno = c(10, 50, 100)) {
  niveis <- sapply(periodos_retorno, function(T) {
    return.level(modelo_gev$modelo, return.period = T)
  })
  
  return(data.frame(
    periodo_retorno = periodos_retorno,
    nivel_retorno = niveis
  ))
}

# Selecionar limiar para GPD
selecionar_limiar <- function(dados, quantis = seq(0.9, 0.99, by = 0.01)) {
  resultados <- lapply(quantis, function(q) {
    limiar <- quantile(dados, q)
    excessos <- dados[dados > limiar]
    
    list(
      quantil = q,
      limiar = limiar,
      n_excessos = length(excessos),
      proporcao = length(excessos) / length(dados)
    )
  })
  
  return(do.call(rbind, lapply(resultados, as.data.frame)))
}

# Análise de máximos por bloco
maximos_por_bloco <- function(dados, datas, tamanho_bloco = "year") {
  df <- data.frame(data = datas, valor = dados)
  
  if (tamanho_bloco == "year") {
    df$bloco <- format(df$data, "%Y")
  } else if (tamanho_bloco == "month") {
    df$bloco <- format(df$data, "%Y-%m")
  }
  
  maximos <- aggregate(valor ~ bloco, data = df, FUN = max)
  return(maximos)
}

# Probabilidade de excedência
probabilidade_excedencia <- function(modelo_gev, valor) {
  params <- modelo_gev$modelo$results$par
  mu <- params["location"]
  sigma <- params["scale"]
  xi <- params["shape"]
  
  if (abs(xi) < 1e-6) {
    # Gumbel
    prob <- 1 - exp(-exp(-(valor - mu) / sigma))
  } else {
    z <- 1 + xi * (valor - mu) / sigma
    if (z > 0) {
      prob <- 1 - exp(-z^(-1/xi))
    } else {
      prob <- ifelse(xi > 0, 1, 0)
    }
  }
  
  return(prob)
}

cat("Módulo 17 - Análise de Extremos carregado\n")
