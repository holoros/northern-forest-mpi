suppressMessages(library(data.table))
D <- "/home/aaron/jobs/garcia_ns_20261207/data"
P <- fread(file.path(D,"garcia_ns_pairs.csv"))
tgl <- as.character(sort(unique(P$TG1))); tgn <- tgl[-1]
prl <- sort(unique(substr(P$eco,1,3))); prn <- prl[-1]
out <- list()
add <- function(fit, term, est, se=NA, n=NA, extra="") out[[length(out)+1]] <<- data.table(fit=fit, term=term, estimate=est, se=se, n=n, extra=extra)
h <- readRDS(file.path(D,"fit_height.rds"))
nm <- c("logA_intercept","b","c", paste0("logA_tg",tgn)); for(i in seq_along(h$par)) add("height_CR", nm[i], h$par[i], NA, NA, paste0("obj SSE ",h$value," conv ",h$convergence))
for(m in c("M0","M1","M2")){
  x <- readRDS(file.path(D,paste0("fit_density_",m,".rds")))
  nm <- c("a","g","b0", if(m!="M0") paste0("tg",tgn), if(m=="M2") paste0("prov",prn))
  for(i in seq_along(x$par)) add(paste0("density_",m), nm[i], x$par[i], NA, NA, paste0("SSE ",x$value," conv ",x$convergence))
  x <- readRDS(file.path(D,paste0("fit_mort_",m,".rds")))
  nm <- c("b0","k", if(m!="M0") paste0("tg",tgn), if(m=="M2") paste0("prov",prn))
  for(i in seq_along(x$par)) add(paste0("mort_",m), nm[i], x$par[i], NA, NA, paste0("SSE ",x$value," conv ",x$convergence))
}
for(f in c("fit_ba","fit_ba_log","fit_surv_S0","fit_surv_S1","fit_surv_S2","fit_surv_S3")){
  x <- readRDS(file.path(D,paste0(f,".rds"))); s <- summary(x)$coef
  for(i in seq_len(nrow(s))) add(f, rownames(s)[i], s[i,1], s[i,2], length(residuals(x)), if(inherits(x,"glm")) paste0("AIC ",AIC(x)) else paste0("R2 ",round(summary(x)$r.squared,4)))
}
fwrite(rbindlist(out), "/home/aaron/jobs/param_registry_20261211/trackA/_work/garcia_pooled_coefs.csv")
cat("rows", length(out), "\n")
