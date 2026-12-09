## Time-based, relative-density mortality for the stand-level state-space model (six states, public FIA).
## dN/dt = -r * N * RD^k , RD = SDI/SDImax (metric, brms plot SDImax mean), SDI = N_tph*(QMD_cm/25.4)^1.605.
## QMD(t) interpolated linearly between the two observed visits (mortality equation conditioned on observed size growth).
## r = exp(b0 + modifiers). Euler, 0.25 yr steps (iterative annualization). All visit pairs. seed 20261103.
suppressMessages(library(data.table)); set.seed(20261103)
P <- fread("~/jobs/garcia_ns_20261207/data/garcia_ns_pairs.csv")
raw <- "/tmp/garcia_ns_raw"
keys <- rbindlist(lapply(c("ME","NH","VT","MN","WI","MI"), function(s)
  fread(file.path(raw,paste0(s,"_PLOT.csv")), select=c("CN","STATECD","UNITCD","COUNTYCD","PLOT"))))
keys[, id:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="-")]
sm <- fread("~/jobs/sdimax_check_20261006/brms.SDImax.1-27-24.csv", select=c("ID","SDImax.mean"))
P <- merge(P, keys[,.(PLT_CN1=CN,id)], by="PLT_CN1"); P <- merge(P, sm, by.x="id", by.y="ID")
setnames(P,"SDImax.mean","smax")
P <- P[N1>0 & N2>0 & BA1>0 & BA2>0 & N2<=N1*1.0 & is.finite(smax) & smax>0]   # mortality-only pairs: N2<=N1 (ingrowth excluded by DIA>=5 threshold ambiguity noted)
P[, q1:=sqrt(BA1/(0.005454*N1))*2.54][, q2:=sqrt(BA2/(0.005454*N2))*2.54]
P[, tg:=factor(TG1)][, prov:=factor(substr(eco,1,3))]
cat("pairs used", nrow(P), " by state:\n"); print(P[,.N,by=state])
pred <- function(par, d, Xb){
  b0<-par[1]; k<-par[2]; lr <- b0 + (if(ncol(Xb)>0) as.vector(Xb%*%par[-(1:2)]) else 0)
  r <- exp(lr); N <- d$N1*2.471; n <- 4*max(d$dt)
  steps <- round(4*d$dt); h <- 0.25
  Nt <- N
  for(s in seq_len(n)){
    act <- s<=steps
    q <- d$q1 + (d$q2-d$q1)*pmin((s-0.5)*h/d$dt,1)
    rd <- Nt*(q/25.4)^1.605/d$smax
    Nt <- ifelse(act, Nt*exp(-r*rd^k*h), Nt)
  }
  Nt/2.471
}
obj <- function(par,d,Xb){ p<-pred(par,d,Xb); e<-log(d$N2)-log(p); if(any(!is.finite(e))) return(1e12); sum(e^2) }
mm <- function(d,f) if(is.null(f)) matrix(0,nrow(d),0) else model.matrix(f,d)[,-1,drop=FALSE]
fit <- function(d,f){ Xb<-mm(d,f); kx<-ncol(Xb); best<-NULL
  for(b0 in c(-6,-4)) for(k0 in c(1,3)){
    o<-tryCatch(optim(c(b0,k0,rep(0,kx)),obj,d=d,Xb=Xb,method="L-BFGS-B",lower=c(-14,0,rep(-4,kx)),upper=c(2,12,rep(4,kx)),control=list(maxit=200)),error=function(e)NULL)
    if(!is.null(o)&&is.finite(o$value)&&(is.null(best)||o$value<best$value)) best<-o }
  best }
evalm <- function(par,d,f){ p<-pred(par,d,mm(d,f)); c(n=nrow(d),rmse_logN=sqrt(mean((log(d$N2)-log(p))^2)),
  biasN_pct=100*mean(p-d$N2)/mean(d$N2), rmseN_pct=100*sqrt(mean((p-d$N2)^2))/mean(d$N2)) }
forms <- list(M0=NULL, M1=~tg, M2=~tg+prov); res<-list()
for(m in names(forms)){ f<-forms[[m]]; full<-fit(P,f)
  cat(m,"SSE",full$value,"conv",full$convergence,"b0,k:",round(full$par[1:2],4),"\n")
  cv <- rbindlist(lapply(unique(P$state), function(s){ tr<-copy(P[state!=s]); te<-copy(P[state==s])
    if(!is.null(f)) for(v in c("tg","prov")) if(v %in% all.vars(f)){ tr[[v]]<-droplevels(tr[[v]]); te<-te[get(v)%in%levels(tr[[v]])]; te[[v]]<-factor(te[[v]],levels=levels(tr[[v]])) }
    o<-fit(tr,f); as.data.table(t(evalm(o$par,te,f)))[,state:=s] }))
  cv[,model:=m]; res[[m]]<-cv; print(cv); saveRDS(full,file.path("~/jobs/garcia_ns_20261207/data",paste0("fit_mort_",m,".rds"))) }
fwrite(rbindlist(res),"~/jobs/garcia_ns_20261207/data/fit_mort_loso_cv.csv"); cat("DONE\n")
