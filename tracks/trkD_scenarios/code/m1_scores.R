## M1 (pooled harvest module + logit HCS), fit on all six-state pairs (in-sample; used only to RANK stands), predicted for frame stands.
suppressMessages({library(data.table);library(nnet)}); set.seed(20261103)
d <- "~/jobs/harvest_ns_20261207/data"
H <- fread(file.path(d,"harvest_pairs.csv"),colClasses=list(character=c("PREV_PLT_CN","PLT_CN2")))
h <- fread(file.path(d,"hcs_at_pairs.csv"),colClasses=list(character="PLT_CN2")); H <- merge(H,h,by="PLT_CN2")
H <- H[is.finite(hcs_p_any) & hcs_p_any>0 & hcs_p_any<1]; H[, lh:=qlogis(hcs_p_any)]
H[, choice:=factor(choice,levels=c("None","Partial","Final"))][, own:=relevel(factor(own),ref="Family")]
m <- multinom(choice ~ own + RD1 + I(RD1^2) + log(vol1) + swshare + ELEV + lh, H, trace=FALSE, maxit=500)
P <- predict(m,H,type="probs"); H[, p_any:=1-P[,"None"]][, p_fin:=P[,"Final"]/(1-P[,"None"])]
cat("pairs used",nrow(H),"mean p_any",round(mean(H$p_any),4),"obs any",round(mean(H$choice!="None"),4),"\n")
## state x median removal ratio by choice (observed)
R <- H[choice!="None", .(eff=median(ratio)), by=.(state,choice)]; fwrite(R,"removal_ratio_state_choice.csv")
H[, ogrp:=fifelse(own=="Federal","Federal",fifelse(own=="StateLocal","State/Local","Private"))]
fb <- H[, .(fb_any=mean(p_any),fb_fin=mean(p_fin)), by=.(state,ogrp)]
out <- list()
for (s in c("ME","NH","VT","MI","WI","MN")) {
  f <- fread(sprintf("~/jobs/mike_scenarios_20261207/inputs/%s/frame.csv",s),colClasses=list(character=c("PLT_CN","STAND_ID")))
  f[, ogrp:=fifelse(owner=="Federal","Federal",fifelse(owner %in% c("State","Local govt"),"State/Local","Private"))]
  a <- H[,.(PLT_CN2,p_any,p_fin)]; b <- unique(H[,.(PREV_PLT_CN,p_any,p_fin)],by="PREV_PLT_CN")
  f <- merge(f,a,by.x="PLT_CN",by.y="PLT_CN2",all.x=TRUE); setnames(f,c("p_any","p_fin"),c("a2","f2"))
  f <- merge(f,b,by.x="PLT_CN",by.y="PREV_PLT_CN",all.x=TRUE); setnames(f,c("p_any","p_fin"),c("a1","f1"))
  f <- merge(f,fb[state==s],by="ogrp",all.x=TRUE,sort=FALSE)
  f[, src:=fifelse(!is.na(a2),"pair2",fifelse(!is.na(a1),"pair1","fallback"))]
  f[, p_any:=fifelse(!is.na(a2),a2,fifelse(!is.na(a1),a1,fb_any))][, p_fin:=fifelse(!is.na(a2),f2,fifelse(!is.na(f1),f1,fb_fin))]
  out[[s]] <- f[,.(state=s,STAND_ID,PLT_CN,owner,RESERVCD,src,p_any,p_fin)]
}
O <- rbindlist(out); fwrite(O,"m1_scores_frame.csv"); print(O[,.(n=.N,pair2=mean(src=="pair2"),pair1=mean(src=="pair1"),fb=mean(src=="fallback"),mean_p=mean(p_any),na=sum(is.na(p_any))),by=state])
