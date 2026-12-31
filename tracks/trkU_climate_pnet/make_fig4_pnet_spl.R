#!/usr/bin/env Rscript
# Figure 4 (draft, 28 Dec 2026): Maine aboveground live carbon to 2125, reference climate and two GCMs x two SSPs.
# Rows: LANDIS-II Biomass Succession with a growth index; PnET-Succession, climate and CO2 changed (addendum I, SpinupLayers, three seeds);
# PnET-Succession, climate changed with CO2 held at the reference level (addendum J, seed 1234). Run from this folder: Rscript make_fig4_pnet_spl.R [harvest] [outdir]
suppressPackageStartupMessages(library(ggplot2))
a <- commandArgs(trailingOnly = TRUE); hv <- if (length(a)) a[1] else "bau_fia_matched"; od <- if (length(a) > 1) a[2] else "."
L <- read.csv("landis_index_trajectories_2125_summary.csv", stringsAsFactors = FALSE)
M <- c("LANDIS-II, growth index", "PnET-Succession, climate and CO\u2082", "PnET-Succession, climate only (CO\u2082 held)")
L <- data.frame(model = M[1], harvest = L$harvest, climate = ifelse(L$gcm %in% c("ref", "reference") | L$ssp %in% c("ref", "reference"), "ref", paste(L$gcm, L$ssp, sep = "_")),
                year = L$year, mean = L$TgC_foliage_mean, lo = L$TgC_foliage_min, hi = L$TgC_foliage_max)
S <- read.csv("cells_trajectories_spl.csv", stringsAsFactors = FALSE); S <- S[S$s == 8 & S$m == 1, ]
ag <- function(x, lab) { g <- aggregate(TgC_foliage ~ harvest + climate + year, x, function(v) c(mean(v), min(v), max(v)))
  data.frame(model = lab, harvest = g$harvest, climate = g$climate, year = g$year, mean = g$TgC_foliage[, 1], lo = g$TgC_foliage[, 2], hi = g$TgC_foliage[, 3]) }
P <- ag(S[!grepl("only", S$climate), ], M[2])
C <- S[S$seed == 1234 & (grepl("climonly", S$climate) | S$climate == "ref"), ]; C$climate <- sub("_climonly", "", C$climate); C <- ag(C, M[3])
d <- rbind(L, P, C); d <- d[d$harvest == hv, ]; cat("rows by model:", table(d$model), "\n")
ref <- d[d$climate == "ref", ]; scn <- d[d$climate != "ref", ]
scn$ssp <- sub(".*_", "", scn$climate); scn$gcm <- sub("_ssp.*", "", scn$climate)
a2 <- rbind(do.call(rbind, lapply(c("ssp245", "ssp585"), function(s) transform(ref, ssp = s, gcm = "ref"))), scn)
gl <- c(ref = "Reference climate", MPIESM12HR = "MPI-ESM1-2-HR (least warming)", UKESM10LL = "UKESM1-0-LL (most warming)"); stopifnot(all(a2$gcm %in% names(gl)))
a2$gcm <- factor(unname(gl[a2$gcm]), levels = unname(gl)); a2$ssp <- factor(a2$ssp, levels = c("ssp245", "ssp585"), labels = c("SSP2-4.5", "SSP5-8.5"))
a2$model <- factor(a2$model, levels = M)
pal <- setNames(c("#1a3d28", "#2c7fb8", "#d95f0e"), unname(gl))
p <- ggplot(a2, aes(year, mean, colour = gcm, fill = gcm)) + geom_ribbon(aes(ymin = lo, ymax = hi), alpha = 0.25, colour = NA) + geom_line(linewidth = 0.8) +
  facet_grid(model ~ ssp, scales = "free_y", labeller = labeller(model = label_wrap_gen(22))) +
  scale_colour_manual(values = pal, name = NULL) + scale_fill_manual(values = pal, name = NULL) + scale_x_continuous(breaks = seq(2025, 2125, 25)) +
  labs(x = "Year", y = expression(bold("Aboveground live carbon (Tg C)"))) + theme_bw(base_size = 13) +
  theme(panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = "#e3ebe6"), panel.border = element_rect(colour = "#1a3d28"),
        strip.background = element_rect(fill = "#e8f0ea", colour = "#1a3d28"), strip.text = element_text(face = "bold", colour = "#1a3d28", size = 10),
        axis.title = element_text(face = "bold"), legend.position = "bottom", legend.text = element_text(size = 10.5))
out <- file.path(od, paste0("fig4_climate_landis_pnet_maine_", hv, "_DRAFT_2026-12-28"))
ggsave(paste0(out, ".png"), p, width = 180, height = 200, units = "mm", dpi = 300); ggsave(paste0(out, ".pdf"), p, width = 180, height = 200, units = "mm", device = cairo_pdf)
ggsave(paste0(out, "_thumb.png"), p, width = 180, height = 200, units = "mm", dpi = 90); cat("done", out, "\n")
