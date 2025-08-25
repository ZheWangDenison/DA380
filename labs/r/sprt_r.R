
# labs/r/sprt_r.R
sprt_single <- function(p_true,
                        p0 = 0.5, p1 = 0.7,
                        alpha = 0.05, beta = 0.10,
                        max_n = 500,
                        seed = 123) {
  set.seed(seed)
  A <- (1 - beta) / alpha
  B <- beta / (1 - alpha)
  logA <- log(A); logB <- log(B)
  logLR <- 0; n <- 0L; k <- 0L
  history <- data.frame(n = integer(0), k = integer(0), logLR = numeric(0))
  while (n < max_n) {
    x <- rbinom(1, 1, p_true)
    n <- n + 1L; k <- k + x
    inc <- if (x == 1) log(p1 / p0) else log((1 - p1) / (1 - p0))
    logLR <- logLR + inc
    history <- rbind(history, data.frame(n = n, k = k, logLR = logLR))
    if (logLR >= logA) { decision <- "Reject H0 (accept H1)"; break }
    if (logLR <= logB) { decision <- "Fail to reject H0"; break }
  }
  if (n == max_n && !(logLR >= logA || logLR <= logB)) {
    decision <- "Max N reached (no crossing): default to Fail to reject H0"
  }
  list(n = n, k = k, logLR = logLR, decision = decision,
       thresholds = list(logA = logA, logB = logB),
       history = history)
}

sprt_sim <- function(n_sims, p_true,
                     p0 = 0.5, p1 = 0.7,
                     alpha = 0.05, beta = 0.10,
                     max_n = 500) {
  Ns <- integer(n_sims); rej <- logical(n_sims)
  for (s in seq_len(n_sims)) {
    out <- sprt_single(p_true, p0, p1, alpha, beta, max_n, seed = s)
    Ns[s] <- out$n; rej[s] <- grepl("Reject H0", out$decision)
  }
  list(mean_N = mean(Ns), median_N = median(Ns),
       prop_reject = mean(rej), Ns = Ns)
}
