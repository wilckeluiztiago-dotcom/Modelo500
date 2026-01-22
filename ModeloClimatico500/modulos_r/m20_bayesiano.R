# ============================================================================
# Modelo Climático do Brasil - Módulo 20
# Inferência Bayesiana em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

# Estimação Bayesiana de parâmetros climáticos
estimacao_bayesiana_normal <- function(dados, prior_mu = 0, prior_sigma = 10, prior_tau = 1) {
  # Prior: μ ~ N(prior_mu, prior_sigma²)
  # Likelihood: X|μ,σ² ~ N(μ, σ²)
  
  n <- length(dados)
  x_bar <- mean(dados)
  s2 <- var(dados)
  
  # Posterior para μ (assumindo σ² conhecido)
  sigma2_known <- s2
  
  # Precisão do prior
  tau_prior <- 1 / prior_sigma^2
  
  # Precisão dos dados
  tau_dados <- n / sigma2_known
  
  # Posterior
  tau_posterior <- tau_prior + tau_dados
  mu_posterior <- (tau_prior * prior_mu + tau_dados * x_bar) / tau_posterior
  sigma_posterior <- sqrt(1 / tau_posterior)
  
  # Intervalo de credibilidade 95%
  ic_95 <- c(
    mu_posterior - 1.96 * sigma_posterior,
    mu_posterior + 1.96 * sigma_posterior
  )
  
  return(list(
    mu_posterior = mu_posterior,
    sigma_posterior = sigma_posterior,
    ic_95_inferior = ic_95[1],
    ic_95_superior = ic_95[2],
    atualizacao = (x_bar - prior_mu) * tau_dados / tau_posterior
  ))
}

# Monte Carlo para propagação de incerteza
monte_carlo_clima <- function(func, params, n_sim = 10000) {
  # params é uma lista com 'media' e 'desvio' para cada parâmetro
  
  resultados <- numeric(n_sim)
  
  for (i in 1:n_sim) {
    params_sim <- lapply(params, function(p) {
      rnorm(1, p$media, p$desvio)
    })
    resultados[i] <- do.call(func, params_sim)
  }
  
  return(list(
    media = mean(resultados),
    desvio = sd(resultados),
    quantis = quantile(resultados, probs = c(0.025, 0.25, 0.5, 0.75, 0.975)),
    simulacoes = resultados
  ))
}

# Modelo hierárquico simples
modelo_hierarquico <- function(dados_por_grupo) {
  # Modelo: Y_ij ~ N(μ_j, σ²)
  #         μ_j ~ N(μ, τ²)
  
  n_grupos <- length(dados_por_grupo)
  medias_grupo <- sapply(dados_por_grupo, mean)
  vars_grupo <- sapply(dados_por_grupo, var)
  ns <- sapply(dados_por_grupo, length)
  
  # Estimativa da média global
  mu_global <- mean(medias_grupo)
  
  # Variância entre grupos
  tau2 <- var(medias_grupo)
  
  # Variância dentro dos grupos
  sigma2 <- mean(vars_grupo)
  
  # Shrinkage para cada grupo
  shrinkage <- tau2 / (tau2 + sigma2 / ns)
  
  # Estimativas encolhidas
  medias_shrunk <- shrinkage * medias_grupo + (1 - shrinkage) * mu_global
  
  return(list(
    mu_global = mu_global,
    tau2_entre_grupos = tau2,
    sigma2_dentro_grupos = sigma2,
    medias_grupo = medias_grupo,
    medias_shrunk = medias_shrunk,
    shrinkage = shrinkage
  ))
}

# Fator de Bayes simplificado
calcular_fator_bayes <- function(dados, modelo1_loglik, modelo2_loglik) {
  # Aproximação BIC
  bf_log <- modelo1_loglik - modelo2_loglik
  return(exp(bf_log))
}

cat("Módulo 20 - Inferência Bayesiana carregado\n")
