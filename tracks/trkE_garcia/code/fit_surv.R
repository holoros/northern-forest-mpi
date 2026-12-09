## Tree-level annual survival for the Garcia stand model mortality side. Public FIADB, six states.
## P(die over dt) = 1 - exp(-exp(eta)*dt)  (cloglog, offset log dt, iterative-annualization consistent).
## eta = a + b1*lnDIA1 + b2*RD1 (+ tg, prov). Consecutive-visit pairs only (min dt per PLT_CN1) so trees are not reused.
## RD1 = plot SDI/SDImax, SDImax = brms plot mean (metric). seed 20261103.
suppressMessages(library(data.table)); set.seed(20261103)
D <- "~/jobs/garcia_ns_20261207/data"; raw <- "/tmp/garcia_ns_raw"
P <- fread(file.path(D,"garcia_ns_pairs.csv"))
keys <- rbindlist(lapply(c("ME","NH","VT","MN","WI","MI"), function(s) fread(file.path(raw,paste0(s,"_PLOT.csv")), select=c("CN","STATECD","UNITCD","COUNTYCD","PLOT"))))
keys[, id:=paste(STATECD,UNITCD,COUNTYCD,PLOT,sep="-")]
sm <- fread("~/jobs/sdimax_check_20261006/brms.SDImax.1-27-24.csv", select=c("ID","SDImax.mean"))
P <- merge(P, keys[,.(PLT_CN1=CN,id)], by="PLT_CN1"); P <- merge(P, sm, by.x="id", by.y="ID"); setnames(P,"SDImax.mean","smax")
P <- P[N1>0 & BA1>0 & smax>0]; setorder(P,PLT_CN1,dt); P <- P[,.SD[1],by=PLT_CN1]
P[, q1:=sqrt(BA1/(0.005454*N1))*2.54][, RD1:=N1*2.471*(q1/25.4)^1.605/smax]
P[, tg:=factor(TG1)][, prov:=factor(substr(eco,1,3))]
cat("pairs",nrow(P),"RD1 q:",round(quantile(P$RD1,c(.05,.25,.5,.75,.95)),3),"\n")
tr <- rbindlist(lapply(c("ME","NH","VT","MN","WI","MI"), function(s) fread(file.path(raw,paste0(s,"_TREE.csv")), select=c("CN","PLT_CN","PREV_TRE_CN","STATUSCD","DIA"))[,st:=s]))
t2 <- tr[PLT_CN %in% P$PLT_CN2 & !is.na(PREV_TRE_CN) & STATUSCD %in% 1:2, .(PLT_CN2=PLT_CN, PREV_TRE_CN, dead=as.integer(STATUSCD==2))]
t1 <- tr[PLT_CN %in% P$PLT_CN1 & STATUSCD==1 & DIA>=5, .(PREV_TRE_CN=CN, PLT_CN1=PLT_CN, DIA1=DIA)]
T <- merge(t2,t1,by="PREV_TRE_CN"); T <- merge(T,P[,.(PLT_CN1,PLT_CN2,dt,RD1,tg,prov,state)],by=c("PLT_CN1","PLT_CN2"))
T[, lnD:=log(DIA1)]
cat("trees",nrow(T),"died",sum(T$dead)," annual mort %:",round(100*sum(T$dead)/sum(T$dt),3),"\n")
print(T[, .(n=.N, ann_mort_pct=100*sum(dead)/sum(dt)), by=state])
T[, rdc:=cut(RD1,c(0,.3,.45,.6,.75,1.5,Inf))]; print(T[, .(n=.N, ann_mort_pct=100*sum(dead)/sum(dt)), by=rdc][order(rdc)])
T[, dcl:=cut(DIA1,c(5,8,12,16,24,Inf),right=FALSE)]; print(T[, .(n=.N, ann_mort_pct=100*sum(dead)/sum(dt)), by=dcl][order(dcl)])
fm <- list(S0=dead~lnD+I(lnD^2)+offset(log(dt)), S1=dead~lnD+I(lnD^2)+RD1+offset(log(dt)),
           S2=dead~lnD+I(lnD^2)+RD1+I(RD1^2)+lnD:RD1+offset(log(dt)),
           S3=dead~lnD+I(lnD^2)+RD1+I(RD1^2)+lnD:RD1+tg+prov+offset(log(dt)))
ll <- function(m,d){ p<-predict(m,d,type="response"); p<-pmin(pmax(p,1e-9),1-1e-9); -2*sum(d$dead*log(p)+(1-d$dead)*log(1-p)) }
res <- list()
for(n in names(fm)){ m <- glm(fm[[n]], binomial(link="cloglog"), T); saveRDS(m, file.path(D,paste0("fit_surv_",n,".rds")))
  cat(n,"AIC",round(AIC(m),1),"\n"); if(n=="S1"||n=="S0") print(round(summary(m)$coef,4))
  cv <- rbindlist(lapply(unique(T$state), function(s){ a<-T[state!=s]; b<-T[state==s]
    if(n=="S3"){ a[,tg:=droplevels(tg)][,prov:=droplevels(prov)]; b<-b[tg%in%levels(a$tg)&prov%in%levels(a$prov)]; b[,tg:=factor(tg,levels(a$tg))][,prov:=factor(prov,levels(a$prov))] }
    mm <- glm(fm[[n]], binomial(link="cloglog"), a)
    data.table(state=s, n=nrow(b), dev_per_tree=ll(mm,b)/nrow(b), pred_mort=sum(predict(mm,b,type="response")), obs_mort=sum(b$dead)) }))
  cv[,model:=n]; res[[n]]<-cv }
R <- rbindlist(res); R[, bias_pct:=100*(pred_mort-obs_mort)/obs_mort]; print(R[,.(dev=weighted.mean(dev_per_tree,n)),by=model]); print(dcast(R,state~model,value.var="bias_pct"))
fwrite(R,file.path(D,"fit_surv_loso_cv.csv")); cat("DONE\n")
