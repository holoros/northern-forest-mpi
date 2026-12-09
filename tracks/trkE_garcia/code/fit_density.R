## Garcia-type density (self-thinning) equation, six states. Base fit to all pairs, then modifiers on beta.
## S = sqrt(43560/N) (mean spacing, ft). S2^a = S1^a - (b*H1)^g + (b*H2)^g ; b = b0*exp(modifier).
## Ladder: M0 base, M1 +forest type group, M2 +type group +ecoregion province. Leave-one-state-out CV. seed 20261103.
suppressMessages(library(data.table)); set.seed(20261103)
P <- fread("~/jobs/garcia_ns_20261207/data/garcia_ns_pairs.csv")
P <- P[H2>=H1 & N1>0 & N2>0 & is.finite(H1) & is.finite(H2)]
P[, S1:=sqrt(43560/N1)][, S2:=sqrt(43560/N2)]
P[, tg:=factor(TG1)][, prov:=factor(substr(eco,1,3))]
# trim extreme annualized mortality rates (0.5% tails), as in the SE fit
r <- P[, log(N1/N2)/dt]; q <- quantile(r, c(.005,.995)); P <- P[r>=q[1] & r<=q[2]]
cat("pairs after trim", nrow(P), "\n")
pred <- function(par, d, Xb){
  a<-par[1]; g<-par[2]; b<-exp(par[3] + (if(ncol(Xb)>0) Xb%*%par[-(1:3)] else 0))
  (d$S1^a - (b*d$H1)^g + (b*d$H2)^g)^(1/a)
}
obj <- function(par, d, Xb){ p<-pred(par,d,Xb); bad<-!is.finite(p)|p<=0
  e<-log(d$S2)-log(p); e[bad]<-NA; sum(e^2,na.rm=TRUE)+1e6*sum(bad) }
mm <- function(d, f) if(is.null(f)) matrix(0,nrow(d),0) else model.matrix(f,d)[,-1,drop=FALSE]
fit <- function(d, f, Xlev){
  Xb <- mm(d,f); k <- ncol(Xb)
  best<-NULL
  for(a0 in c(2,4)) for(b0 in c(log(0.02),log(0.08))) for(g0 in c(3,5)){
    o<-tryCatch(optim(c(a0,g0,b0,rep(0,k)),obj,d=d,Xb=Xb,method="L-BFGS-B",
        lower=c(.3,.3,log(1e-4),rep(-3,k)),upper=c(12,12,log(2),rep(3,k)),control=list(maxit=400)),error=function(e)NULL)
    if(!is.null(o)&&is.finite(o$value)&&(is.null(best)||o$value<best$value)) best<-o }
  best }
evalm <- function(par, d, f){ Xb<-mm(d,f); p<-pred(par,d,Xb); ok<-is.finite(p)&p>0
  N2p<-43560/p^2; c(n=sum(ok), rmse_logS=sqrt(mean((log(d$S2)-log(p))[ok]^2)),
    biasN_pct=100*mean(N2p[ok]-d$N2[ok])/mean(d$N2[ok]), rmseN_pct=100*sqrt(mean((N2p[ok]-d$N2[ok])^2))/mean(d$N2[ok])) }
forms <- list(M0=NULL, M1=~tg, M2=~tg+prov)
res <- list()
for(m in names(forms)){
  f <- forms[[m]]
  full <- fit(P,f); cat(m,"full-sample SSE",full$value,"conv",full$convergence,"a,g,b0:",round(full$par[1:3],4),"\n")
  # leave-one-state-out: levels unseen in training are dropped to base via factor re-leveling
  cv <- rbindlist(lapply(unique(P$state), function(s){
    tr <- P[state!=s]; te <- P[state==s]
    if(!is.null(f)){ for(v in c("tg","prov")) if(v %in% all.vars(f)){ tr[[v]]<-droplevels(tr[[v]]); te<-te[get(v) %in% levels(tr[[v]])]; te[[v]]<-factor(te[[v]],levels=levels(tr[[v]])) } }
    o <- fit(tr,f); as.data.table(t(c(evalm(o$par,te,f))))[, state:=s] }))
  cv[, model:=m]; res[[m]] <- cv
  print(cv)
  saveRDS(full, file=file.path("~/jobs/garcia_ns_20261207/data", paste0("fit_density_",m,".rds")))
}
fwrite(rbindlist(res), "~/jobs/garcia_ns_20261207/data/fit_density_loso_cv.csv")
cat("DONE\n")
