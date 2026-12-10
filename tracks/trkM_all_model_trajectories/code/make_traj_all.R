## Figure 5 of the technical report: 50 year no harvest trajectories for every model, by state.
## usage: Rscript make_traj_all.R REPO_ROOT OUT_DIR
## Inputs (all inside the repo): tracks/trkD_scenarios (FVS), trkH_fia_curves_nohv (FIA yield curves),
## trkL_statewide_noharvest_osm_acd (OSM, AcadianGY), and this track's results/traj_other_engines_noharvest.csv (CBM, CEM, LANDIS-II).
suppressMessages({library(dplyr); library(readr); library(ggplot2)})
a <- commandArgs(TRUE); root <- a[1]; out <- a[2]; dir.create(out, showWarnings=FALSE, recursive=TRUE)
T <- file.path(root, "tracks")
oth <- read_csv(file.path(T,"trkM_all_model_trajectories/results/traj_other_engines_noharvest.csv"), show_col_types=FALSE) |>
  transmute(state, Model=engine, t=years_from_start, value)
fvs <- read_csv(file.path(T,"trkD_scenarios/results/state_by_year_totals.csv"), show_col_types=FALSE) |>
  filter(scenario=="NOH", year<=2050) |>
  transmute(state, Model=ifelse(arm=="default","FVS default (volume)","FVS recalibrated (volume)"), t=year-2000, value=vol_total_Mm3)
fia <- read_csv(file.path(T,"trkH_fia_curves_nohv/results/fia_curves_nohv_all.csv"), show_col_types=FALSE) |>
  filter(scenario=="no_harvest", climate=="baseline", year<=2075) |>
  transmute(state, Model="FIA yield curves", t=year-2025, value=mmt_agc_mean)
L <- file.path(T,"trkL_statewide_noharvest_osm_acd/results")
ev <- bind_rows(read_csv(file.path(L,"trajectory_osm_eval.csv"), show_col_types=FALSE),
  read_csv(file.path(L,"trajectory_acadiangy141_eval.csv"), show_col_types=FALSE),
  read_csv(file.path(L,"trajectory_acadiangy143_eval.csv"), show_col_types=FALSE)) |>
  filter(pool=="ag_live", scenario=="no_harvest") |>
  transmute(state="ME", Model=recode(engine, osm="OSM", acd141="AcadianGY 14.1", acd143="AcadianGY 14.3"), t=year-2025, value)
x <- bind_rows(oth,fvs,fia,ev) |> filter(t<=50) |> group_by(state,Model) |> arrange(t) |>
  mutate(idx=100*value/first(value)) |> ungroup()
sm <- x |> group_by(state,Model) |> summarise(n_points=n(), years=max(t), start_value=first(value), end_value=last(value), change_pct=round(last(idx)-100,1), .groups="drop")
write_csv(sm, file.path(out,"trajectory_summary_by_state_model.csv")); print(sm, n=60)
cols <- c("FVS default (volume)"="#7a1f1f","FVS recalibrated (volume)"="#d1603d","OSM"="#1a3d28","AcadianGY 14.1"="#c5a55a","AcadianGY 14.3"="#2b6f9e",
 "CBM-CFS3 (FVS curves)"="#6a4c93","CBM-CFS3 (Gompertz curves)"="#b5539f","CEM"="#2a9d8f","LANDIS-II"="#e07a1f","FIA yield curves"="#4d4d4d")
x$Model <- factor(x$Model, levels=names(cols))
x$lab <- factor(x$state, levels=c("ME","NH","VT","MI","WI","MN"), labels=paste0("(",letters[1:6],") ",c("Maine","New Hampshire","Vermont","Michigan","Wisconsin","Minnesota")))
f <- ggplot(x,aes(t,idx,colour=Model,linetype=Model))+geom_line(linewidth=1)+facet_wrap(~lab,ncol=3,scales="free_y")+
  scale_colour_manual(values=cols,limits=names(cols),drop=FALSE)+
  scale_linetype_manual(values=setNames(ifelse(grepl("volume",names(cols)),"22","solid"),names(cols)),limits=names(cols),drop=FALSE)+
  scale_x_continuous(breaks=seq(0,50,10))+coord_cartesian(xlim=c(0,50))+
  labs(x="Years from start",y="Index (start = 100)")+
  guides(colour=guide_legend(nrow=3,byrow=TRUE),linetype=guide_legend(nrow=3,byrow=TRUE))+
  theme_classic(base_size=12)+theme(legend.position="bottom",legend.title=element_blank(),legend.key.width=unit(1.6,"cm"),
   strip.background=element_blank(),strip.text=element_text(face="bold",size=12,hjust=0))
ggsave(file.path(out,"fig5_noharvest_trajectories_all_models.png"),f,width=12,height=8,dpi=300,bg="white")
