#!/usr/bin/env Rscript
# Figure 4 (draft): Maine aboveground live carbon to 2125 under the reference climate and two GCMs x two SSPs, harvest matched to FIA removals.
# Rows: LANDIS-II with the temperature and moisture index (release_2125), PnET-Succession with published parameters (m = 1.0) and with calibrated foliar N (m = 1.6).
suppressPackageStartupMessages(library(ggplot2))
T <- path.expand("~/perseus_me/tracks/climate")
L <- read.csv(file.path(T, "release_2125/trajectories_2125_summary.csv"), stringsAsFactors = FALSE)
L <- data.frame(model = "LANDIS-II, growth index", harvest = L$harvest, climate = ifelse(L$gcm %in% c("ref", "reference") | L$ssp %in% c("ref", "reference"), "ref", paste(L$gcm, L$ssp, sep = "_")),
                year = L$year, mean = L$TgC_foliage_mean, lo = L$TgC_foliage_min, hi = L$TgC_foliage_max)
P <- read.csv(file.path(T, "release_pnet/pnet_trajectories_summary.csv"), stringsAsFactors = FALSE)
P <- data.frame(model = ifelse(P$m == 1, "PnET-Succession, published parameters", "PnET-Succession, calibrated foliar N"), harvest = P$harvest, climate = P$climate,
                year = P$year, mean = P$TgC_mean, lo = P$TgC_min, hi = P$TgC_max)
d <- rbind(L, P); hv <- commandArgs(trailingOnly = TRUE); hv <- if (length(hv)) hv[1] else "bau_fia_matched"; d <- d[d$harvest == hv, ]
cat("climates:", unique(d$climate), "\n")
ref <- d[d$climate == "ref", ]; scn <- d[d$climate != "ref", ]
scn$ssp <- sub(".*_", "", scn$climate); scn$gcm <- sub("_ssp.*", "", scn$climate)
ref2 <- do.call(rbind, lapply(c("ssp245", "ssp585"), function(s) transform(ref, ssp = s, gcm = "ref")))
a <- rbind(ref2, scn)
gl <- c(ref = "Reference climate", MPIESM12HR = "MPI-ESM1-2-HR (least warming)", UKESM10LL = "UKESM1-0-LL (most warming)"); stopifnot(all(a$gcm %in% names(gl)))
a$gcm <- factor(unname(gl[a$gcm]), levels = unname(gl)); a$ssp <- factor(a$ssp, levels = c("ssp245", "ssp585"), labels = c("SSP2-4.5", "SSP5-8.5"))
a$model <- factor(a$model, levels = c("LANDIS-II, growth index", "PnET-Succession, published parameters", "PnET-Succession, calibrated foliar N"))
pal <- setNames(c("#1a3d28", "#2c7fb8", "#d95f0e"), unname(gl))
p <- ggplot(a, aes(year, mean, colour = gcm, fill = gcm)) + geom_ribbon(aes(ymin = lo, ymax = hi), alpha = 0.25, colour = NA) + geom_line(linewidth = 0.8) +
  facet_grid(model ~ ssp, scales = "free_y", labeller = labeller(model = label_wrap_gen(22))) +
  scale_colour_manual(values = pal, name = NULL) + scale_fill_manual(values = pal, name = NULL) + scale_x_continuous(breaks = seq(2025, 2125, 25)) +
  labs(x = "Year", y = "Aboveground live carbon (Tg C)") + theme_bw(base_size = 13) +
  theme(panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = "#e3ebe6"), panel.border = element_rect(colour = "#1a3d28"),
        strip.background = element_rect(fill = "#e8f0ea", colour = "#1a3d28"), strip.text = element_text(face = "bold", colour = "#1a3d28", size = 10),
        axis.title = element_text(face = "bold"), legend.position = "bottom", legend.text = element_text(size = 10.5))
out <- file.path(T, "release_pnet", paste0("fig4_climate_landis_pnet_maine_", hv, "_DRAFT_2026-12-25"))
ggsave(paste0(out, ".png"), p, width = 180, height = 200, units = "mm", dpi = 300); ggsave(paste0(out, ".pdf"), p, width = 180, height = 200, units = "mm")
ggsave(paste0(out, "_thumb.png"), p, width = 180, height = 200, units = "mm", dpi = 90); cat("done", out, "\n")
