## Dominant height (Richards ADA, annualized) and BA growth for the Garcia-type stand model. Public FIA pairs, six states. seed 20261103.
## H: H2 = 1.3 + (H1-1.3)^... use Chapman-Richards difference: Y2 = A*(1-(1-(Y1/A)^(1/c))*exp(-b*dt))^c, Y = H-1.3 (m); modifiers on A by tg.
## BA: d lnBA / dt = a0 + a1*lnBA + a2*RD + a3*lnHdom_rel (+tg), fitted on the annual scale with Euler 1-yr steps (iterative annualization).
suppressMessages(library(data.table)); set.seed(20261103)
D <- "~/jobs/garcia_ns_20261207/data"; P <- fread(file.path(D,"garcia_ns_pairs.csv"))
P <- P[H1>0 & H2>0 & BA1>0 & BA2>0 & N1>0]; P[, tg:=factor(TG1)]
## H1,H2 units check
cat("H1 q",round(quantile(P$H1,c(.05,.5,.95)),1)," BA1 q",round(quantile(P$BA1,c(.05,.5,.95)),1),"\n")
Hs <- if(median(P$H1)>40) 0.3048 else 1   # ft to m if needed
P[, y1:=pmax(H1*Hs-1.3,0.5)][, y2:=pmax(H2*Hs-1.3,0.5)]
predY <- function(par,d,Xa){ A<-exp(par[1]+ (if(ncol(Xa)>0) as.vector(Xa%*%par[-(1:3)]) else 0)); b<-par[2]; cc<-par[3]
  y1<-pmin(d$y1,A*0.999); A*(1-(1-(y1/A)^(1/cc))*exp(-b*d$dt))^cc }
obj <- function(par,d,Xa){ p<-predY(par,d,Xa); if(any(!is.finite(p))) return(1e12); sum((d$y2-p)^2) }
Xa <- model.matrix(~tg,P)[,-1,drop=FALSE]
fitH <- function(d,Xa){ best<-NULL; for(c0 in c(1,2)) for(b0 in c(.01,.03)){
  o<-tryCatch(optim(c(log(30),b0,c0,rep(0,ncol(Xa))),obj,d=d,Xa=Xa,method="L-BFGS-B",lower=c(2,1e-4,0.3,rep(-1,ncol(Xa))),upper=c(5,.5,6,rep(1,ncol(Xa)))),error=function(e)NULL)
  if(!is.null(o)&&(is.null(best)||o$value<best$value)) best<-o }; best }
h <- fitH(P,Xa); cat("H fit conv",h$convergence,"A0",round(exp(h$par[1]),1),"b",round(h$par[2],4),"c",round(h$par[3],3),"\n")
p <- predY(h$par,P,Xa); cat("H rmse m",round(sqrt(mean((P$y2-p)^2)),2)," bias %",round(100*mean(p-P$y2)/mean(P$y2),2),"\n")
cvH <- rbindlist(lapply(unique(P$state),function(s){ tr<-P[state!=s]; te<-P[state==s]; Xt<-model.matrix(~tg,tr)[,-1,drop=FALSE]
  o<-fitH(tr,Xt); lv<-levels(droplevels(tr$tg)); te<-te[tg%in%lv]; te[,tg:=factor(tg,levels=levels(P$tg))]
  Xe<-model.matrix(~tg,te)[,-1,drop=FALSE]; Xe<-Xe[,colnames(Xt),drop=FALSE]; pp<-predY(o$par,te,Xe)
  data.table(state=s,n=nrow(te),rmse=sqrt(mean((te$y2-pp)^2)),bias_pct=100*mean(pp-te$y2)/mean(te$y2)) })); print(cvH)
saveRDS(h,file.path(D,"fit_height.rds")); fwrite(cvH,file.path(D,"fit_height_loso_cv.csv"))
## BA growth on annual log scale
P[, rd:=N1*2.471*((sqrt(BA1/(0.005454*N1))*2.54)/25.4)^1.605/ 900]   # provisional scale; real RD from fit_surv join in pipeline step
P[, g:=(log(BA2)-log(BA1))/dt]; P[, lb:=log(BA1)][, dh:=(y2-y1)/dt]
mb <- lm(g~lb+rd+dh+tg,P); print(round(summary(mb)$coef[1:4,],4)); cat("BA ann growth R2",round(summary(mb)$r.squared,3),"\n")
cat("DONE\n")
