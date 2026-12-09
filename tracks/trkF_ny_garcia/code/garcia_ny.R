## Garcia-type stand model as a scorable engine, step 1: C2 net growth on the common pair set, plot-fold cross-fit.
## Fit on Garcia pairs from plots NOT in the scored fold; score the common pairs of that fold. Public FIA fit data; restricted pair inputs stay on this server.
suppressMessages(library(data.table)); set.seed(20261103)
raw <- "/home/aaron/jobs/garcia_ny_20261209/raw"; sts <- c("ME","NH","VT","MI","WI","MN"); sts_s <- "NY"; fitst <- sts; sts <- c(sts,"NY"); H <- Sys.getenv("HOME")
findin <- function(s){ for(p in c(file.path(H,"perseus_me/ncasi_rc/inputs",s,"restricted"), file.path(H,"perseus_me/ncasi_rc",s,"restricted"))) if(file.exists(file.path(p,"pairs_std/pairs_built.csv"))) return(p); NA }
keys <- rbindlist(lapply(sts,function(s) fread(file.path(raw,paste0(s,"_PLOT.csv")),select=c("CN","STATECD","UNITCD","COUNTYCD","PLOT"),colClasses=list(character="CN"))))
keys[, loc:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="_")][, id:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="-")]
sm <- fread(file.path(H,"jobs/sdimax_check_20261006/brms.SDImax.1-27-24.csv"),select=c("ID","SDImax.mean")); setnames(sm,c("id","smax"))
rt <- fread(file.path(raw,"REF_FOREST_TYPE.csv"),select=c("VALUE","TYPGRPCD")); setnames(rt,c("FT","TG"))
g3f <- function(tg) factor(fifelse(tg<400,"sw",fifelse(tg<500,"mw","hw")),levels=c("sw","mw","hw"))
fo <- rbindlist(lapply(fitst,function(s){p<-findin(s); if(is.na(p)) return(NULL); f<-file.path(p,"folds"); ff<-file.path(f,"folds_locations_appended.csv"); if(!file.exists(ff)) ff<-file.path(f,"folds_locations.csv"); x<-fread(ff); x[,st:=s]; x}))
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
## common pairs
res <- list()
dall <- list()
for(s in sts){
  p <- findin(s); if(is.na(p)){ cat(s,"no inputs\n"); next }
  pb <- fread(file.path(p,"pairs_std/pairs_built.csv")); tb <- fread(file.path(p,"pairs_std/trees_built.csv"),colClasses=list(character="pair_id"))
  a1 <- fread(file.path("restricted",paste0("a1_",s,".csv")),colClasses=list(character="pair_id"))[,.(pair_id=as.character(pair_id),obs=obs_net_a1b)]
  tb <- tb[DIA>=5 & is.finite(HT)]; 
  v <- tb[, {q<-quantile(DIA,.75); .(N=sum(TPA_UNADJ), BA=sum(0.005454*DIA^2*TPA_UNADJ), Hd=mean(HT[DIA>=q]))}, by=pair_id]
  pb[, pair_id:=trimws(as.character(pair_id))]; v[, pair_id:=trimws(as.character(pair_id))]; pb[, t1_id:=trimws(as.character(t1_id))]; d <- merge(pb,v,by="pair_id"); d <- merge(d,a1,by="pair_id")
  d <- merge(d, keys[,.(t1_id=as.character(CN),loc,id)], by="t1_id"); d <- merge(d, sm, by="id"); d <- merge(d, fo, by="loc", all.x=TRUE)
  d <- merge(d, rt, by.x="FORTYPCD", by.y="FT", all.x=TRUE); d <- d[is.finite(TG)&is.finite(obs)&smax>0&N>0&BA>0&Hd>H0+1&is.finite(fold)|s=="NY"]
  d[, g3:=g3f(TG)]; if(s=="NY") d[, fold:=1L] else dall[[s]] <- d
  out <- list()
  for(f in (if(s=="NY") 1L else 1:2)){
    trn <- if(s=="NY") P else P[is.na(fold) | fold!=f]; fit <- fitG(trn); sc <- d[fold==f]
    ## biomass relation from training-fold scored pairs at t1
    tr2 <- if(s=="NY") rbindlist(dall,fill=TRUE) else d[fold!=f]; tr2[, sw:=as.integer(g3=="sw")]; sc[, sw:=as.integer(g3=="sw")]; bm <- lm(log(B1_Mgha)~log(BA)+log(Hd)+log(N)+sw, tr2)
    BA <- sc$BA; N <- sc$N; Hh <- sc$Hd; gi <- as.integer(sc$g3); sm_ <- sc$smax
    mk <- function(BA,N,Hh) data.frame(BA=BA,N=N,Hd=Hh,sw=sc$sw)
    B1 <- exp(predict(bm, mk(BA,N,Hh)))
    for(k in 1:8){
      ss <- pmin(1,pmax(0,sc$REMPER-(k-1))); if(all(ss<=0)) break
      q <- sqrt(BA/(0.005454*N))*2.54; lrd <- log(pmax(N*2.471*(q/25.4)^1.605/sm_,0.02))
      Hn <- crpred(fit$h, Hh-H0, ss, gi)+H0; dh <- (Hn-Hh)*0.3048/pmax(ss,1e-9)
      nd <- data.frame(lb=log(BA),lrd=lrd,dh=dh,g3=sc$g3)
      BA <- BA*exp(predict(fit$ba,nd)*ss); N <- N*exp(predict(fit$n,nd)*ss); Hh <- Hn
    }
    B2 <- exp(predict(bm, mk(BA,N,Hh)))
    out[[f]] <- data.table(state="x", pair_id=sc$pair_id, mod=(B2-B1)/sc$REMPER, obs=sc$obs, w=1)
    out[[f]][, state:=s]
  }
  o <- rbindlist(out); S <- abs(log(max(mean(o$mod),0.01*mean(o$obs))/mean(o$obs))); te <- exp(S)-1
  res[[s]] <- data.table(state=s,n=nrow(o),mean_model_net=mean(o$mod),mean_obs_net=mean(o$obs),ratio=mean(o$mod)/mean(o$obs),S=S,typical_error=te,points=100*max(0,1-te/0.5),pair_r=cor(o$mod,o$obs),pair_rmse=sqrt(mean((o$mod-o$obs)^2)))
  print(res[[s]]); dir.create("restricted",mode="0700",showWarnings=FALSE); fwrite(o,file.path("restricted",paste0("pair_rows_garcia_",s,".csv")))
}
R <- rbindlist(res); fwrite(R,"garcia_ny_summary.csv"); print(R); cat("DONE\n")
