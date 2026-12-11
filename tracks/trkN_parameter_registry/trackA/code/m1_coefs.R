## M1 (pooled harvest module + logit HCS), fit on all six-state pairs (in-sample; used only to RANK stands), predicted for frame stands.
suppressMessages({library(data.table);library(nnet)}); set.seed(20261103)
d <- "~/jobs/harvest_ns_20261207/data"
H <- fread(file.path(d,"harvest_pairs.csv"),colClasses=list(character=c("PREV_PLT_CN","PLT_CN2")))
h <- fread(file.path(d,"hcs_at_pairs.csv"),colClasses=list(character="PLT_CN2")); H <- merge(H,h,by="PLT_CN2")
H <- H[is.finite(hcs_p_any) & hcs_p_any>0 & hcs_p_any<1]; H[, lh:=qlogis(hcs_p_any)]
H[, choice:=factor(choice,levels=c("None","Partial","Final"))][, own:=relevel(factor(own),ref="Family")]
m <- multinom(choice ~ own + RD1 + I(RD1^2) + log(vol1) + swshare + ELEV + lh, H, trace=FALSE, maxit=500)
P <- predict(m,H,type="probs"); H[, p_any:=1-P[,"None"]][, p_fin:=P[,"Final"]/(1-P[,"None"])]
cat("N_PAIRS", nrow(H), " by state:\n"); print(H[, .N, by=state])
cf <- coef(m); se <- summary(m)$standard.errors
R <- rbindlist(lapply(rownames(cf), function(r) data.table(outcome=r, term=colnames(cf), estimate=as.numeric(cf[r,]), se=as.numeric(se[r,]), n=nrow(H))))
fwrite(R, "/home/aaron/jobs/param_registry_20261211/trackA/hcm2_m1_multinom_coefs.csv"); print(R); cat("DONE\n")
