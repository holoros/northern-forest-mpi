## Placebo for the land value test: permute land value within state, refit LOSO, compare M12p with M1. Also a row-shuffle rerun of the real M12 vs M1 difference.
suppressMessages({library(data.table);library(nnet)}); set.seed(99)
d <- "~/jobs/harvest_ns_20261207/data"
H <- Reduce(function(a,b) merge(a,b,by="PLT_CN2"), list(fread(file.path(d,"harvest_pairs.csv")), fread(file.path(d,"hcs_at_pairs.csv")), fread(file.path(d,"harvest_layers_at_pairs.csv"))[,.(PLT_CN2,pid)], fread("nolte_at_pairs.csv")))
H <- H[is.finite(hcs_p_any)&hcs_p_any>0&hcs_p_any<1&is.finite(fmv_all)&is.finite(fmv_vacant)]
H[, lh:=qlogis(hcs_p_any)][, choice:=factor(choice,levels=c("None","Partial","Final"))][, own:=relevel(factor(own),ref="Family")]
H <- H[sample(.N)]                      # row shuffle
H[, fmv_perm:=sample(fmv_all), by=state]
f0 <- choice ~ own + RD1 + I(RD1^2) + log(vol1) + swshare + ELEV
F <- list(M1=update(f0,.~.+lh), M12=update(f0,.~.+lh+fmv_all), M12p=update(f0,.~.+lh+fmv_perm))
ll <- function(p,y) -log(pmax(p[cbind(seq_along(y),as.integer(y))],1e-9))
out <- rbindlist(lapply(unique(H$state),function(s){a<-H[state!=s];b<-H[state==s];b<-b[own%in%unique(a$own)]
  rbindlist(lapply(names(F),function(n){m<-multinom(F[[n]],a,trace=FALSE,maxit=400);p<-predict(m,b,type="probs"); data.table(state=s,model=n,l=ll(p,b$choice))}))}))
R <- out[, .(logloss=mean(l)),by=model]; print(R); cat("M12-M1",round(R[model=="M12",logloss]-R[model=="M1",logloss],5)," M12p-M1",round(R[model=="M12p",logloss]-R[model=="M1",logloss],5),"\n"); fwrite(R,"nolte_placebo.csv"); cat("DONE\n")
