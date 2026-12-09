## Biomass-mapping test: apply the t1 biomass relation to OBSERVED t2 stand variables. If the mapped change reproduces observed net growth, the Garcia C2 shortfall is in the dynamics; if not, it is in the mapping.
suppressMessages(library(data.table)); H <- Sys.getenv("HOME")
P <- fread(file.path(H,"jobs/garcia_ns_20261207/data/garcia_ns_pairs.csv"),colClasses=list(character=c("PLT_CN1","PLT_CN2")))
P <- P[N1>0&N2>0&BA1>0&BA2>0&H1>5.5&H2>5.5]
res <- list()
for(s in c("ME","NH","VT","MI","WI","MN","NY")){
  p <- file.path(H,"perseus_me/ncasi_rc/inputs",s,"restricted"); if(!file.exists(file.path(p,"pairs_std/pairs_built.csv"))) p <- file.path(H,"perseus_me/ncasi_rc",s,"restricted")
  f <- file.path(p,"pairs_std/pairs_built.csv"); if(!file.exists(f)) next
  pb <- fread(f,colClasses=list(character=c("pair_id","t1_id"))); pb[, t1_id:=trimws(t1_id)]
  d <- merge(pb, P, by.x="t1_id", by.y="PLT_CN1"); if(nrow(d)<50){cat(s,"n",nrow(d),"\n"); next}
  d <- d[B1_Mgha>0 & is.finite(obs_net) & abs(dt-REMPER)<0.75]; d[, sw:=as.integer(TG1<400)]
  set.seed(1); d[, k:=sample(rep(1:2,length.out=.N))]; d[, m1:=NA_real_][, m2:=NA_real_]
  for(f2 in 1:2){ bm <- lm(log(B1_Mgha)~log(BA1)+log(H1)+log(N1)+sw, d[k!=f2])
    d[k==f2, m1:=exp(predict(bm,.SD))]; d[k==f2, m2:=exp(predict(bm,data.frame(BA1=BA2,H1=H2,N1=N2,sw=sw)))] }
  d[, map:=(m2-m1)/dt][, obsB:=(B2_Mgha-B1_Mgha)/REMPER]
  res[[s]] <- data.table(state=s,n=nrow(d),mapped_net=mean(d$map),obs_net=mean(d$obs_net),obs_dB=mean(d$obsB,na.rm=TRUE),ratio_map_obsnet=mean(d$map)/mean(d$obs_net),ratio_map_dB=mean(d$map)/mean(d$obsB,na.rm=TRUE),r=cor(d$map,d$obs_net),slope_obs_on_map=coef(lm(obs_net~map,d))[2],mean_dt=mean(d$dt),mean_REMPER=mean(d$REMPER))
}
R <- rbindlist(res); fwrite(R,"maptest_matched_summary.csv"); print(R)
