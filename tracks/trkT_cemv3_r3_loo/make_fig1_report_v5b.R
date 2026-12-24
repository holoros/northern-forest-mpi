## Technical report figures, CRSF house register (theme_wl tokens; showtext not installed on this host, so the installed sans is used).
## Inputs are aggregate tables only. Outputs: fig1..fig4 PNG at 300 dpi plus 72 dpi thumbnails.
suppressMessages({library(ggplot2); library(data.table); library(patchwork)})
H <- Sys.getenv("HOME")
wl <- list(poi="#134a31", context="#9DB2C0", band="#79bde9", ink="#14201a", muted="#4a5750", faint="#5f6b65", rule="#d3dcd6",
           cat=c("#0072b2","#e69f00","#009e73","#cc79a7","#56b4e9","#d55e00"))
theme_wl <- function(b=13) theme_minimal(base_size=b) + theme(panel.grid.minor=element_blank(), panel.grid.major=element_line(colour=wl$rule, linewidth=0.3),
  plot.title=element_text(face="bold", size=rel(1.25), colour=wl$ink), plot.subtitle=element_text(colour=wl$muted), axis.title=element_text(face="bold", colour=wl$ink),
  axis.text=element_text(colour=wl$muted), strip.text=element_text(face="bold", hjust=0, colour=wl$ink), plot.caption=element_text(colour=wl$faint, hjust=0, size=rel(0.75)),
  plot.title.position="plot", plot.caption.position="plot", plot.background=element_rect(fill="white", colour=NA), legend.position="top", legend.title=element_text(face="bold"))
sv <- function(p, f, w, h){ ggsave(paste0(f,".png"), p, width=w, height=h, dpi=300); ggsave(paste0(f,"_thumb.png"), p, width=w, height=h, dpi=72) }
SN <- c(ME="Maine",NH="New Hampshire",VT="Vermont",MI="Michigan",WI="Wisconsin",MN="Minnesota"); so <- names(SN)

## Figure 1: MPI by model and state with 95% bootstrap interval in each cell
S <- fread("/tmp/nfz/holoros-northern-forest-mpi-89e332e/data/fig1_scorecard_v5b.csv")[in_headline_scorecard==TRUE]
lab <- c(fvs="FVS default", fvs_recal="FVS recalibrated", osm="OSM", acd141="AcadianGY 14.1", acd143="AcadianGY 14.3", cem="CEM", landis="LANDIS-II", cbm_gated="CBM, FVS curves", cbm_af="CBM, Gompertz", fia_curves="FIA yield curves", E_state="Ensemble")
cat("models:", paste(unique(S$model), collapse=", "), "\n")
S <- S[model %in% names(lab)][, m:=factor(lab[model], levels=rev(unique(lab)))][, st:=factor(SN[state], levels=SN)]
S[, txt:=sprintf("%.0f\n%.0f to %.0f", MPI, lo95, hi95)][, tier2:=tier!=1]
p1 <- ggplot(S, aes(st, m, fill=MPI)) + geom_tile(colour="white", linewidth=1.2) +
  geom_text(aes(label=txt, fontface=ifelse(tier2,"italic","bold")), size=3.1, lineheight=0.9, colour=ifelse(S$MPI>62 | S$MPI<38,"white",wl$ink)) +
  scale_fill_gradient2(low="#b2182b", mid="#f7f3d6", high=wl$poi, midpoint=55, limits=c(0,100), name="MPI (0 to 100)") +
  scale_x_discrete(position="top") + labs(x=NULL, y=NULL) + theme_wl() + theme(panel.grid=element_blank(), legend.key.width=unit(1.6,"cm"))
sv(p1, "fig1_mpi_scorecard", 9, 6.2)
