suppressMessages(library(data.table))
D <- "/home/aaron/jobs/garcia_ns_20261207/data"
P <- fread(file.path(D,"garcia_ns_pairs.csv"))
for (f in c("fit_height","fit_density_M0","fit_density_M1","fit_density_M2","fit_mort_M0","fit_mort_M1","fit_mort_M2")) {
  x <- readRDS(file.path(D, paste0(f,".rds")))
  cat("###", f, "class", class(x), "\n"); cat("par:", format(x$par, digits=15), "\nvalue:", x$value, " conv:", x$convergence, "\n")
}
cat("TG1 levels all:", sort(unique(P$TG1)), "\n")
cat("prov levels all:", sort(unique(substr(P$eco,1,3))), "\n")
for (f in c("fit_ba","fit_ba_log","fit_surv_S0","fit_surv_S1","fit_surv_S2","fit_surv_S3")) {
  x <- readRDS(file.path(D, paste0(f,".rds")))
  cat("###", f, "class", class(x), "\n")
  if (inherits(x,"lm")||inherits(x,"glm")) { s <- summary(x)$coef; print(format(s, digits=10)); cat("nobs", length(residuals(x)), "\n"); if(inherits(x,"glm")) cat("AIC",AIC(x),"\n") } else { str(x, max.level=1) }
}
