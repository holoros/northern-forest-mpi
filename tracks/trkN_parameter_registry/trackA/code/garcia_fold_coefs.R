## Garcia-type stand model as a scorable engine, step 1: C2 net growth on the common pair set, plot-fold cross-fit.
## Fit on Garcia pairs from plots NOT in the scored fold; score the common pairs of that fold. Public FIA fit data; restricted pair inputs stay on this server.
suppressMessages(library(data.table)); set.seed(20261103)
raw <- "/tmp/garcia_ns_raw"; sts <- c("ME","NH","VT","MI","WI","MN"); H <- Sys.getenv("HOME")
findin <- function(s){ for(p in c(file.path(H,"perseus_me/ncasi_rc/inputs",s,"restricted"), file.path(H,"perseus_me/ncasi_rc",s,"restricted"))) if(file.exists(file.path(p,"pairs_std/pairs_built.csv"))) return(p); NA }
keys <- rbindlist(lapply(sts,function(s) fread(file.path(raw,paste0(s,"_PLOT.csv")),select=c("CN","STATECD","UNITCD","COUNTYCD","PLOT"),colClasses=list(character="CN"))))
keys[, loc:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="_")][, id:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="-")]
sm <- fread(file.path(H,"jobs/sdimax_check_20261006/brms.SDImax.1-27-24.csv"),select=c("ID","SDImax.mean")); setnames(sm,c("id","smax"))
rt <- fread(file.path(raw,"REF_FOREST_TYPE.csv"),select=c("VALUE","TYPGRPCD")); setnames(rt,c("FT","TG"))
g3f <- function(tg) factor(fifelse(tg<400,"sw",fifelse(tg<500,"mw","hw")),levels=c("sw","mw","hw"))
fo <- rbindlist(lapply(sts,function(s){p<-findin(s); if(is.na(p)) return(NULL); f<-file.path(p,"folds"); ff<-file.path(f,"folds_locations_appended.csv"); if(!file.exists(ff)) ff<-file.path(f,"folds_locations.csv"); x<-fread(ff); x[,st:=s]; x}))
fo <- unique(fo[,.(loc,fold)])
## Garcia fit pairs
P <- fread(file.path(H,"jobs/garcia_ns_20261207/data/garcia_ns_pairs.csv"))
P[, PLT_CN1:=as.character(PLT_CN1)]; P <- merge(P, keys[,.(PLT_CN1=CN,loc,id)], by="PLT_CN1"); P <- merge(P, sm, by="id"); P <- merge(P, fo, by="loc", all.x=TRUE)
P <- P[N1>0&N2>0&BA1>0&BA2>0&H1>0&H2>0&smax>0&is.finite(TG1)]
P[, q1:=sqrt(BA1/(0.005454*N1))*2.54][, RD1:=N1*2.471*(q1/25.4)^1.605/smax][, lrd:=log(pmax(RD1,0.02))][, lb:=log(BA1)]
P[, g3:=g3f(TG1)][, g:=(log(BA2)-log(BA1))/dt][, dh:=(H2-H1)*0.3048/dt][, dn:=log(N2/N1)/dt]
H0 <- 4.5
crpred <- function(par, Y1, dt, g){ A <- exp(par[g]); b <- par[4]; cc <- par[5]; r <- pmin(Y1/A, 0.999); A*(1-(1-r^(1/cc))*exp(-b*dt))^cc }
fitG <- function(D){
  D <- D[H1>H0+1 & H2>H0+1]; gi <- as.integer(D$g3); Y1 <- D$H1-H0; Y2 <- D$H2-H0
  of <- function(p) sum((Y2-crpred(p,Y1,D$dt,gi))^2)
  o <- optim(c(log(110),log(110),log(110),0.01,0.5), of, method="L-BFGS-B", lower=c(3,3,3,0.001,0.1), upper=c(6,6,6,0.1,3))
  list(h=o$par, ba=lm(g~lb+lrd+dh+g3+g3:lrd,D), n=lm(dn~lrd+g3,D))
}
## appended by param registry track A (2026-12-11): unchanged fitG on each fold's training set, coefficients only (aggregates, no pair rows)
rows <- list()
for(f in 1:2){
  trn <- P[is.na(fold) | fold!=f]; D <- trn[H1>H0+1 & H2>H0+1]; fit <- fitG(trn)
  add <- function(nm, est, se=NA) rows[[length(rows)+1]] <<- data.table(fold=f, component=nm[1], term=nm[2], estimate=est, se=se, n=nrow(if(nm[1]=="height") D else trn))
  hp <- fit$h; hn <- c("logA_sw","logA_mw","logA_hw","b","c")
  for(i in 1:5) add(c("height", hn[i]), hp[i])
  for(m in c("ba","n")){ s <- summary(fit[[m]])$coef; for(i in seq_len(nrow(s))) add(c(m, rownames(s)[i]), s[i,1], s[i,2]) }
}
R <- rbindlist(rows); fwrite(R, "/home/aaron/jobs/param_registry_20261211/trackA/garcia_c2_fold_coefs.csv"); print(R, nrows=200); cat("DONE\n")
