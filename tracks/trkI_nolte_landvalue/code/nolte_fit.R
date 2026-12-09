## LOSO test of Nolte land value (ln USD/ha, raster units as distributed) in the harvest choice model, six states, same rows for every model.
suppressMessages({library(data.table);library(nnet)}); set.seed(20261103)
d <- "~/jobs/harvest_ns_20261207/data"
P <- fread(file.path(d,"harvest_pairs.csv")); hc <- fread(file.path(d,"hcs_at_pairs.csv")); L <- fread(file.path(d,"harvest_layers_at_pairs.csv"))[,.(PLT_CN2,pid)]; N <- fread("nolte_at_pairs.csv")
H <- Reduce(function(a,b) merge(a,b,by="PLT_CN2"), list(P,hc,L,N))
H <- H[is.finite(hcs_p_any)&hcs_p_any>0&hcs_p_any<1&is.finite(fmv_all)&is.finite(fmv_vacant)]
H[, lh:=qlogis(hcs_p_any)][, choice:=factor(choice,levels=c("None","Partial","Final"))][, own:=relevel(factor(own),ref="Family")]
cat("rows",nrow(H),"states",paste(sort(unique(H$state)),collapse=","),"\n")
f0 <- choice ~ own + RD1 + I(RD1^2) + log(vol1) + swshare + ELEV
F <- list(M0=f0, M1=update(f0,.~.+lh), M10=update(f0,.~.+fmv_all), M11=update(f0,.~.+fmv_vacant), M12=update(f0,.~.+lh+fmv_all), M13=update(f0,.~.+lh+fmv_vacant))
ll <- function(p,y) -log(pmax(p[cbind(seq_along(y),as.integer(y))],1e-9))
out <- rbindlist(lapply(unique(H$state),function(s){a<-H[state!=s];b<-H[state==s];b<-b[own%in%unique(a$own)]
  rbindlist(lapply(names(F),function(n){m<-multinom(F[[n]],a,trace=FALSE,maxit=400);p<-predict(m,b,type="probs")
   data.table(state=s,PLT_CN2=b$PLT_CN2,pid=b$pid,model=n,l=ll(p,b$choice),obs=as.numeric(b$choice!="None"),pred=1-p[,"None"])}))}))
S <- out[, .(logloss=mean(l),obs=mean(obs),pred=mean(pred)),by=.(state,model)][, bias:=round(100*(pred/obs-1))]
print(dcast(S,state~model,value.var="logloss")); print(dcast(S,state~model,value.var="bias")); print(out[, .(logloss=mean(l)),by=model]); print(S[, .(mean_abs_bias=mean(abs(bias))),by=model])
W <- dcast(out,PLT_CN2+pid+state~model,value.var="l"); pids <- unique(W$pid); setkey(W,pid)
dif <- function(a,b){B<-replicate(300,{ids<-sample(pids,length(pids),TRUE);x<-W[.(ids),nomatch=0];mean(x[[a]]-x[[b]])});c(est=mean(W[[a]]-W[[b]]),lo=unname(quantile(B,.025)),hi=unname(quantile(B,.975)))}
cmp <- rbindlist(lapply(list(c("M1","M0"),c("M10","M0"),c("M11","M0"),c("M12","M1"),c("M13","M1")),function(z)as.data.table(t(c(a=z[1],b=z[2],round(dif(z[1],z[2]),5))))))
print(cmp); full <- multinom(F$M12,H,trace=FALSE,maxit=400); print(round(coef(full)[,c("lh","fmv_all")],3))
fwrite(S,"nolte_loso_by_state.csv"); fwrite(cmp,"nolte_paired_diffs.csv"); fwrite(out[, .(logloss=mean(l)),by=model],"nolte_loso_overall.csv"); cat("DONE\n")
