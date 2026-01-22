# ============================================================================
# Modelo Climático do Brasil - Módulo 15
# Correlação Espacial em R
# Autor: Luiz Tiago Wilcke
# ============================================================================

library(spdep)

# Criar matriz de vizinhança entre estados
criar_matriz_vizinhanca <- function(estados_coords) {
  # estados_coords deve ter colunas: estado, latitude, longitude
  coords <- as.matrix(estados_coords[, c("longitude", "latitude")])
  
  # Vizinhos por distância
  vizinhos <- dnearneigh(coords, 0, 500)  # 500 km
  
  # Pesos espaciais
  pesos <- nb2listw(vizinhos, style = "W", zero.policy = TRUE)
  
  return(list(vizinhos = vizinhos, pesos = pesos))
}

# Índice de Moran (autocorrelação espacial)
calcular_moran <- function(valores, pesos) {
  moran_test <- moran.test(valores, pesos, zero.policy = TRUE)
  
  return(list(
    i_moran = moran_test$estimate["Moran I statistic"],
    expectativa = moran_test$estimate["Expectation"],
    variancia = moran_test$estimate["Variance"],
    z_score = moran_test$statistic,
    p_valor = moran_test$p.value,
    autocorrelacao = ifelse(moran_test$p.value < 0.05,
                           ifelse(moran_test$estimate[1] > 0, "positiva", "negativa"),
                           "não significativa")
  ))
}

# Moran Local (LISA)
calcular_lisa <- function(valores, pesos) {
  lisa <- localmoran(valores, pesos, zero.policy = TRUE)
  
  return(data.frame(
    ii = lisa[, "Ii"],
    expectativa = lisa[, "E.Ii"],
    variancia = lisa[, "Var.Ii"],
    z_score = lisa[, "Z.Ii"],
    p_valor = lisa[, "Pr(z != E(Ii))"]
  ))
}

# Classificar clusters espaciais
classificar_clusters_lisa <- function(valores, lisa_result) {
  media <- mean(valores, na.rm = TRUE)
  alto <- valores > media
  
  cluster <- character(length(valores))
  for (i in seq_along(valores)) {
    if (lisa_result$p_valor[i] < 0.05) {
      if (alto[i] && lisa_result$ii[i] > 0) {
        cluster[i] <- "Alto-Alto"
      } else if (!alto[i] && lisa_result$ii[i] > 0) {
        cluster[i] <- "Baixo-Baixo"
      } else if (alto[i] && lisa_result$ii[i] < 0) {
        cluster[i] <- "Alto-Baixo"
      } else {
        cluster[i] <- "Baixo-Alto"
      }
    } else {
      cluster[i] <- "Não significativo"
    }
  }
  
  return(cluster)
}

# Correlação espacial cruzada
correlacao_espacial_cruzada <- function(x, y, pesos) {
  n <- length(x)
  
  x_padrao <- (x - mean(x)) / sd(x)
  y_padrao <- (y - mean(y)) / sd(y)
  
  # Lag espacial de y
  y_lag <- lag.listw(pesos, y_padrao, zero.policy = TRUE)
  
  # Correlação cruzada espacial
  cor_espacial <- cor(x_padrao, y_lag, use = "complete.obs")
  
  return(cor_espacial)
}

cat("Módulo 15 - Correlação Espacial carregado\n")
