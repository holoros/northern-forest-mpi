#!/bin/bash
# 18 Dec 2026: ME case added (source s43/landis_memn/runs/ME/anch_d10_me_current; harvest files from the WI dry run as for MN); otherwise identical to build_run_trkB_cap.sh md5 29ccf3b4...
# ME2: ME harvest species list regenerated from species.txt
# af_mirror comparison C (prereg 2026-10-28 section C). Builds and runs one LANDIS-II cell: ST=MI|WI, H=bau|noharv.
# Inputs copied read only from the registered run s46/landis_miwi_promote/runs/<ST>/confirm_seed1234 (never edited).
# Changes vs registered: Duration 10 -> 50; Output Biomass Timestep 5 -> 10 (output cadence only).
# BAU only: "Biomass Harvest" added (prescription and 0.022 area rate copied from the factorial dry run
#   states_fb_20260930/<ST>/runs/factorial_dryrun_20261003/<ST>_clim_baseline_harv_baseline/biomass-harvest.txt),
#   a PartialHarvest HarvestReductionParameters row added to biomass_succession.txt (same values as the dry run row),
#   and 270 m management-area.tif (1 on active ecoregion cells, 0 elsewhere) and stands.tif (one stand per active cell)
#   built on the ecoregions.tif grid because the dry run rasters are 30 m placeholders (BLOCKED in its manifest).
#   Original Wind (in the dry run) is NOT included: the registered runs have no wind and the task is BAU harvest only.
set -uo pipefail
B=/fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015; W=$B/../trkB_landis_20261216; L=/fs/scratch/PUOM0008/crsfaaron/landis2
L0=/fs/scratch/PUOM0008/crsfaaron/landis2/states_fb_20260930
case $ST in
 MI|WI) SRC=$B/s46/landis_miwi_promote/runs/$ST/confirm_seed1234;;
 NH) SRC=$L0/NH/runs/fit_20261015_d10_confirm_a2.55_b3.25_r2;;
 VT) SRC=$L0/VT/runs/fit_20261015_d10_confirm_a2.30_b2.90_r2;;
 MN) SRC=$B/s43/landis_memn/runs/MN/anch_d10_mn_pe0.1;;
 ME) SRC=$B/s43/landis_memn/runs/ME/anch_d10_me_current;;
 *) echo BAD_ST; exit 2;;
esac
DRY=$L/states_fb_20260930/$ST/runs/factorial_dryrun_20261003/${ST}_clim_baseline_harv_baseline
case $ST in MN|ME) DRY=$L/states_fb_20260930/WI/runs/factorial_dryrun_20261003/WI_clim_baseline_harv_baseline;; esac
R=$W/runs/$ST/${H}${CAPTAG:-}_d50_seed1234
[ -e "$R/Landis-log.txt" ] && { echo "SKIP $R has a log"; exit 0; }
mkdir -p "$R/output/biomass" "$R/output/harvest"
for f in scenario.txt biomass_succession.txt climate.csv climate-generator.txt species.txt SpeciesData.csv ecoregions.txt ecoregions.tif \
         initial-communities.csv initial-communities.tif output_biomass.txt build_summary.csv SppEcoregionData_fia.csv RUN_SPEC.txt; do
  cp "$SRC/$f" "$R/$f" || { echo "COPY FAIL $f"; exit 3; }; done
( cd "$SRC" && md5sum scenario.txt biomass_succession.txt SppEcoregionData_fia.csv SpeciesData.csv initial-communities.csv initial-communities.tif ecoregions.tif ) > "$R/SOURCE_MD5.txt"
if [ -n "${CAPTAG:-}" ]; then
  module load gcc/12.3.0 R/4.4.0 >/dev/null 2>&1
  P99=/fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s43/landis_memn/out/bmax_vs_fia_p99_formal_20261102.csv
  R_DIR="$R" ST="$ST" P99="$P99" Rscript -e '
    d <- read.csv(file.path(Sys.getenv("R_DIR"),"SppEcoregionData_fia.csv"), check.names=FALSE)
    p <- read.csv(Sys.getenv("P99")); p <- p[p$state==Sys.getenv("ST"),]
    cap <- setNames(p$fia_p99_Mgha*100, p$eco)
    cp <- cap[as.character(d$EcoregionName)]; stopifnot(!anyNA(cp))
    n <- sum(d$BiomassMax > cp); d$BiomassMax <- pmin(d$BiomassMax, cp)
    write.csv(d, file.path(Sys.getenv("R_DIR"),"SppEcoregionData_fia.csv"), row.names=FALSE, quote=FALSE)
    cat("CAP rows capped", n, "of", nrow(d), "\n")'
  echo "capped BiomassMax at FIA p99 (formal_20261102 table)" >> "$R/SOURCE_MD5.txt"
fi
sed -i -E "s/^(Duration[[:space:]]+)[0-9]+/\150/" "$R/scenario.txt"
grep -q "^RandomNumberSeed[[:space:]]*1234$" "$R/scenario.txt" || { echo SEED_NOT_1234; exit 6; }
sed -i -E "s/^(Timestep[[:space:]]+)5$/\110/" "$R/output_biomass.txt"
if [ "$H" = h2pct ]; then
  sed "s#^\"Output Biomass\"#\"Biomass Harvest\"      biomass-harvest.txt\n\"Output Biomass\"#" "$R/scenario.txt" > "$R/s.tmp" && mv "$R/s.tmp" "$R/scenario.txt"
  cp "$DRY/biomass-harvest.txt" "$R/biomass-harvest.txt"; md5sum "$DRY/biomass-harvest.txt" >> "$R/SOURCE_MD5.txt"
  if [ "$ST" = ME ]; then   # ME species set differs from the WI dry run list: regenerate the 50 percent removal rows from species.txt
  python3 - "$R" <<'PY'
import sys,re
R=sys.argv[1]; sp=[l.split()[0] for l in open(R+'/species.txt') if l.strip() and not l.startswith(('>>','LandisData','Timestep')) and re.match(r'^[A-Z]',l.split()[0])]
h=open(R+'/biomass-harvest.txt').read().split('\n'); out=[]; skip=False
for l in h:
    if re.match(r'^\s+[A-Z]+\s+1-400\(50%\)\s*$',l):
        if not skip: out += ['        %s    1-400(50%%)'%x for x in sp]; skip=True
        continue
    out.append(l)
open(R+'/biomass-harvest.txt','w').write('\n'.join(out)); print('ME harvest species',sp)
PY
fi
grep -q "PartialHarvest[[:space:]]*0.022" "$R/biomass-harvest.txt" || { echo HARVEST_RATE_NOT_0.022; exit 7; }
  sed -i -E 's/^([[:space:]]*1[[:space:]]+PartialHarvest[[:space:]]+)0\.022$/\12.0%/' "$R/biomass-harvest.txt"; grep -q "PartialHarvest[[:space:]]*2.0%$" "$R/biomass-harvest.txt" || { echo PCT_FIX_FAIL; exit 9; }
  sed -i -E "s/^([[:space:]]*PerseusBA50[[:space:]]+0.5 0.15 0.5 0.0)$/\1\n    PartialHarvest  0.5 0.15 0.5 0.0/" "$R/biomass_succession.txt"
  grep -q "PartialHarvest" "$R/biomass_succession.txt" || { echo HRP_ROW_MISSING; exit 8; }
  module load gcc/12.3.0 gdal/3.7.3 geos/3.12.0 proj/9.2.1 R/4.4.0 >/dev/null 2>&1
  R_DIR="$R" Rscript -e '
    suppressMessages(library(terra)); setwd(Sys.getenv("R_DIR"))
    e <- rast("ecoregions.tif"); v <- values(e)[, 1]
    eco <- read.table("ecoregions.txt", skip = 2, header = FALSE, quote = "\"", stringsAsFactors = FALSE)
    act <- eco$V2[eco$V1 == "yes"]; a <- !is.na(v) & v %in% act
    ma <- e; values(ma) <- ifelse(a, 1L, 0L); st <- e; s <- integer(length(v)); s[a] <- seq_len(sum(a)); values(st) <- s
    writeRaster(ma, "management-area.tif", datatype = "INT4S", overwrite = TRUE)
    writeRaster(st, "stands.tif", datatype = "INT4S", overwrite = TRUE)
    cat("active cells", sum(a), "of", length(v), "; ecoregion codes", paste(act, collapse = " "), "\n")' 2>&1 | grep -v "unknown extent"
fi
cd "$R"; echo "== scenario"; cat scenario.txt; echo "== start $(date +%T)"
apptainer exec --bind /fs/scratch/PUOM0008:/fs/scratch/PUOM0008 \
  --bind $L/patches/Landis.Console.dll:/bin/LANDIS_Linux/build/Release/Landis.Console.dll \
  --bind $L/patches/Landis.Utilities.dll:/bin/LANDIS_Linux/build/Release/Landis.Utilities.dll \
  --bind $R:$R --pwd $R \
  $L/images/landis-ii_v8_allext_v1.0.sif dotnet /bin/LANDIS_Linux/build/Release/Landis.Console.dll scenario.txt > landis_stdout.txt 2>&1
echo "$ST $H LANDIS_EXIT=$? complete=$(grep -c 'Model run is complete' Landis-log.txt) $(date +%T)"
md5sum $L/images/landis-ii_v8_allext_v1.0.sif $L/patches/Landis.Console.dll $L/patches/Landis.Utilities.dll > "$R/ENGINE_MD5.txt"
