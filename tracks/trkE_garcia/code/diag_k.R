suppressMessages(library(data.table)); set.seed(20261103)
src <- readLines("code/fit_mort.R"); i <- grep("^forms <- list", src)
eval(parse(text=src[1:(i-1)]))
d <- P[sample(.N, 3000)]
cat("RD1 quantiles:\n"); d[, rd1:=N1*2.471*(q1/25.4)^1.605/smax]; print(round(quantile(d$rd1,c(.05,.25,.5,.75,.95)),3))
cat("annual mortality %/yr by RD1 tercile:\n"); d[, am:=100*(1-(N2/N1)^(1/dt))]
d[, t:=cut(rd1, quantile(rd1,c(0,1/3,2/3,1)), include.lowest=TRUE)]; print(d[, .(n=.N, mean_am=round(mean(am),2)), by=t][order(t)])
Xb <- matrix(0,nrow(d),0)
for(k in c(0,0.5,1,2,3)){ o<-optim(-4,function(b) obj(c(b,k),d,Xb),method="Brent",lower=-14,upper=2); cat("k",k,"SSE",round(o$value,2),"b0",round(o$par,3),"\n") }
