## Six-state FIA remeasurement pairs for the Garcia stand-level model. Public FIADB tables only.
## State variables per plot visit: N (live TPA, DIA>=5), BA (m2/ha basis kept in ft2/ac), Hdom, FORTYPCD group, ECOSUBCD.
## All visit pairs (i<j) on the same plot, no treatment or disturbance recorded after visit i. Seed n/a (no randomness).
suppressMessages(library(data.table))
options(timeout=1200)
out <- Sys.getenv("OUTDIR", "~/jobs/garcia_ns_20261207/data"); raw <- "/tmp/garcia_ns_raw"; dir.create(raw, showWarnings=FALSE)
states <- c("ME","NH","VT","MN","WI","MI")
base <- "https://apps.fs.usda.gov/fia/datamart/CSV/"
get <- function(st, tb, cols){
  f <- file.path(raw, paste0(st,"_",tb,".csv"))
  if(!file.exists(f) || file.size(f)==0) download.file(paste0(base,st,"_",tb,".csv"), f, method="libcurl", quiet=TRUE)
  fread(f, select=cols, showProgress=FALSE)
}
ref <- file.path(raw,"REF_FOREST_TYPE.csv")
if(!file.exists(ref)) download.file(paste0(base,"REF_FOREST_TYPE.csv"), ref, method="libcurl", quiet=TRUE)
rt <- fread(ref, select=c("VALUE","TYPGRPCD"))
allp <- list()
for(st in states){
  cat(format(Sys.time()), st, "\n")
  pl <- get(st,"PLOT",c("CN","STATECD","UNITCD","COUNTYCD","PLOT","INVYR","MEASYEAR","DESIGNCD","PLOT_STATUS_CD"))
  pg <- get(st,"PLOTGEOM",c("CN","ECOSUBCD")); pl <- merge(pl,pg,by="CN",all.x=TRUE)
  pl <- pl[PLOT_STATUS_CD==1 & DESIGNCD==1 & !is.na(MEASYEAR)]
  cd <- get(st,"COND",c("PLT_CN","CONDID","CONDPROP_UNADJ","FORTYPCD","STDORGCD","TRTCD1","DSTRBCD1","COND_STATUS_CD"))
  cd <- cd[COND_STATUS_CD==1]
  cnt <- cd[,.N,by=PLT_CN]; one <- cnt[N==1,PLT_CN]
  cd <- cd[PLT_CN %in% one & CONDPROP_UNADJ>=0.95]
  cd[, clean := (is.na(TRTCD1)|TRTCD1==0) & (is.na(DSTRBCD1)|DSTRBCD1==0)]
  tr <- get(st,"TREE",c("PLT_CN","STATUSCD","DIA","HT","CCLCD","TPA_UNADJ"))
  tr <- tr[STATUSCD==1 & !is.na(DIA) & DIA>=5 & PLT_CN %in% cd$PLT_CN]
  tr[, ba := 0.005454*DIA^2*TPA_UNADJ]
  agg <- tr[, .(N=sum(TPA_UNADJ), BA=sum(ba)), by=PLT_CN]
  d1 <- tr[!is.na(HT) & CCLCD %in% c(1,2), .(Hdom=mean(HT)), by=PLT_CN]
  d2 <- tr[!is.na(HT), {q<-quantile(DIA,.75); .(Hq=mean(HT[DIA>=q]))}, by=PLT_CN]
  v <- merge(agg, d1, by="PLT_CN", all.x=TRUE); v <- merge(v, d2, by="PLT_CN", all.x=TRUE)
  v[is.na(Hdom), Hdom := Hq]; v[, Hq:=NULL]
  v <- merge(v, cd[,.(PLT_CN,FORTYPCD,clean)], by="PLT_CN")
  v <- merge(v, pl[,.(PLT_CN=CN,STATECD,UNITCD,COUNTYCD,PLOT,MEASYEAR,ECOSUBCD)], by="PLT_CN")
  v <- v[is.finite(Hdom) & Hdom>0 & N>0]
  v[, key := paste(STATECD,UNITCD,COUNTYCD,PLOT)]
  setorder(v,key,MEASYEAR)
  v[, cb := cumsum(!clean), by=key]
  a <- v[, .(key,PLT_CN1=PLT_CN,my1=MEASYEAR,N1=N,BA1=BA,H1=Hdom,FT1=FORTYPCD,eco=ECOSUBCD,cb1=cb)]
  b <- v[, .(key,PLT_CN2=PLT_CN,my2=MEASYEAR,N2=N,BA2=BA,H2=Hdom,FT2=FORTYPCD,cb2=cb)]
  p <- merge(a,b,by="key",allow.cartesian=TRUE)[my2>my1 & cb2==cb1]
  p[, `:=`(state=st, dt=my2-my1)]
  p <- p[dt>=3 & dt<=25]
  p[, cb1:=NULL][, cb2:=NULL]
  p <- merge(p, rt[,.(FT1=VALUE, TG1=TYPGRPCD)], by="FT1", all.x=TRUE)
  allp[[st]] <- p
  cat(st, "visits", nrow(v), "pairs", nrow(p), "\n")
  rm(tr,cd,pl,v,a,b,p); gc(verbose=FALSE)
}
P <- rbindlist(allp)
P[, key:=NULL]
fwrite(P, file.path(out,"garcia_ns_pairs.csv"))
cat("TOTAL pairs", nrow(P), "\n"); print(P[, .N, by=state])
