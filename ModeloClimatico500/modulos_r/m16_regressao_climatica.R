# ============================================================================
# Modelo Climático do Brasil - Módulo 16
# Regressão Climática em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

# Regressão linear simples
regressao_linear <- function(dados, variavel_resposta, variaveis_preditoras) {
  formula <- as.formula(paste(variavel_resposta, "~", paste(variaveis_preditoras, collapse = " + ")))
  modelo <- lm(formula, data = dados)
  
  resumo <- summary(modelo)
  
  return(list(
    modelo = modelo,
    coeficientes = coef(modelo),
    r_quadrado = resumo$r.squared,
    r_quadrado_ajustado = resumo$adj.r.squared,
    erro_padrao = resumo$sigma,
    estatistica_f = resumo$fstatistic[1],
    p_valor_f = pf(resumo$fstatistic[1], resumo$fstatistic[2], resumo$fstatistic[3], lower.tail = FALSE),
    aic = AIC(modelo),
    bic = BIC(modelo)
  ))
}

# Regressão polinomial
regressao_polinomial <- function(dados, y, x, grau = 2) {
  dados$x_orig <- dados[[x]]
  dados$y_orig <- dados[[y]]
  
  formula <- as.formula(paste("y_orig ~ poly(x_orig,", grau, ", raw = TRUE)"))
  modelo <- lm(formula, data = dados)
  
  return(list(
    modelo = modelo,
    grau = grau,
    r_quadrado = summary(modelo)$r.squared
  ))
}

# Seleção de modelo por AIC
selecao_stepwise <- function(dados, variavel_resposta, variaveis_preditoras) {
  formula_completa <- as.formula(paste(variavel_resposta, "~", paste(variaveis_preditoras, collapse = " + ")))
  modelo_completo <- lm(formula_completa, data = dados)
  
  modelo_selecionado <- step(modelo_completo, direction = "both", trace = 0)
  
  return(list(
    modelo = modelo_selecionado,
    variaveis_selecionadas = names(coef(modelo_selecionado))[-1],
    aic = AIC(modelo_selecionado)
  ))
}

# Diagnóstico de regressão
diagnosticar_regressao <- function(modelo) {
  residuos <- residuals(modelo$modelo)
  valores_ajustados <- fitted(modelo$modelo)
  
  # Teste de normalidade dos resíduos
  shapiro <- shapiro.test(residuos[1:min(5000, length(residuos))])
  
  # Teste de homocedasticidade (Breusch-Pagan)
  bp <- lmtest::bptest(modelo$modelo)
  
  # Fator de inflação da variância
  vif_vals <- tryCatch(car::vif(modelo$modelo), error = function(e) NULL)
  
  return(list(
    normalidade_p = shapiro$p.value,
    homocedasticidade_p = bp$p.value,
    vif = vif_vals,
    residuos_normais = shapiro$p.value > 0.05,
    variancia_constante = bp$p.value > 0.05
  ))
}

# Regressão com tendência temporal
regressao_tendencia <- function(dados, variavel, coluna_tempo = "tempo") {
  dados$tempo_num <- as.numeric(dados[[coluna_tempo]])
  
  modelo_linear <- lm(dados[[variavel]] ~ tempo_num, data = dados)
  modelo_quad <- lm(dados[[variavel]] ~ tempo_num + I(tempo_num^2), data = dados)
  
  aic_linear <- AIC(modelo_linear)
  aic_quad <- AIC(modelo_quad)
  
  melhor <- if (aic_linear < aic_quad) "linear" else "quadrático"
  
  return(list(
    modelo_linear = modelo_linear,
    modelo_quadratico = modelo_quad,
    tendencia_linear = coef(modelo_linear)[2],
    melhor_modelo = melhor
  ))
}

cat("Módulo 16 - Regressão Climática carregado\n")
