## BA growth, annualized, true RD (brms SDImax). Bootstrap clustered by 3x3 (forest type group x Hdom tercile as site proxy; ESI not in pair table). seed 20261103.
suppressMessages(library(data.table)); set.seed(20261103)
D <- "~/jobs/garcia_ns_20261207/data"; raw <- "/tmp/garcia_ns_raw"
P <- fread(file.path(D,"garcia_ns_pairs.csv"))
keys <- rbindlist(lapply(c("ME","NH","VT","MN","WI","MI"), function(s) fread(file.path(raw,paste0(s,"_PLOT.csv")), select=c("CN","STATECD","UNITCD","COUNTYCD","PLOT"))))
keys[, id:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="-")]
sm <- fread("~/jobs/sdimax_check_20261006/brms.SDImax.1-27-24.csv", select=c("ID","SDImax.mean"))
P <- merge(P, keys[,.(PLT_CN1=CN,id)], by="PLT_CN1"); P <- merge(P, sm, by.x="id", by.y="ID"); setnames(P,"SDImax.mean","smax")
P <- P[N1>0&BA1>0&BA2>0&H1>0&H2>0&smax>0]
P[, q1:=sqrt(BA1/(0.005454*N1))*2.54][, RD1:=N1*2.471*(q1/25.4)^1.605/smax]
P[, g:=(log(BA2)-log(BA1))/dt][, lb:=log(BA1)][, dh:=(H2-H1)*0.3048/dt]
P[, tg:=factor(TG1)][, ht:=cut(H1,quantile(H1,0:3/3),include.lowest=TRUE,labels=c("low","med","high"))]
P[, g3:=fifelse(TG1<400,"softwood",fifelse(TG1<500,"mixedwood","hardwood"))]; P[, cl:=paste(g3,ht)]; cat("clusters",uniqueN(P$cl)," n",nrow(P),"\n")
P[, lrd:=log(pmax(RD1,0.02))]
f <- g~lb+lrd+dh+tg+tg:lrd
m <- lm(f,P); print(round(summary(m)$coef[1:6,],4)); cat("R2",round(summary(m)$r.squared,3),"\n")
pr <- function(m,d) exp(log(d$BA1)+predict(m,d)*d$dt)
cv <- rbindlist(lapply(unique(P$state),function(s){a<-P[state!=s];b<-P[state==s];b<-b[tg%in%unique(a$tg)];a[,tg:=droplevels(tg)];b[,tg:=factor(tg,levels(a$tg))]
  mm<-lm(f,a);p<-pr(mm,b);data.table(state=s,n=nrow(b),rmse_BA=sqrt(mean((b$BA2-p)^2)),bias_pct=100*mean(p-b$BA2)/mean(b$BA2))})); print(cv)
## clustered bootstrap of RD effect at RD=0.3 and 0.7 on annual dlnBA
cl <- split(P,P$cl); B <- 200
bs <- t(sapply(1:B,function(i){d<-rbindlist(lapply(cl,function(x) x[sample.int(nrow(x),replace=TRUE)])); mb<-lm(f,d)
  nd<-data.table(lb=log(70),lrd=log(c(.3,.7)),dh=0.25,tg=factor(levels(P$tg)[1],levels(P$tg))); predict(mb,nd)}))
cat("annual dlnBA at RD .3/.7 (BA 70): mean",round(colMeans(bs),4)," 95% CI low",round(apply(bs,2,quantile,.025),4)," high",round(apply(bs,2,quantile,.975),4),"\n")
saveRDS(m,file.path(D,"fit_ba_log.rds")); fwrite(cv,file.path(D,"fit_ba_log_loso_cv.csv")); cat("DONE\n")
