#!/bin/bash
#SBATCH --job-name=trkB_fc_fix
#SBATCH --time=01:00:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=2
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/trkB_fc_fix_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/trkB_fc_fix_%j.err
set -u
B=/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208
cd $B/repo
cat > config/scenarios/trkB_nohv_only_2026-12-09.yml <<'EOF'
# Corrected from trkB_nohv_only_2026-12-08.yml, which lacked owner_regimes and scale_rcp (yc_project.R failed at ifelse with a NULL default).
name: trkB_no_harvest_only
management:
  - {id: no_harvest, harvest_multiplier: 0.0, landis_harvest_area_rate: 0.0}
climate:
  - {id: baseline, aliases: [not_modeled, none, current], scale_rcp: 0.0}
owner_regimes:
  default: NIPF
  Industrial:   {type: clearcut, R: 45}
  NIPF:         {type: partial, E: 20, f: 0.30}
  State:        {type: partial, E: 25, f: 0.25}
  Public-Other: {type: partial, E: 30, f: 0.15}
EOF
module purge; module load gcc/12.3.0 R/4.4.0
for ST in ME NH VT MI WI MN; do
  p() { python3 -c 'import yaml,sys; print(yaml.safe_load(open("engines/fia_curves/engine.yaml"))["hosts"][sys.argv[1]][sys.argv[2]].replace("{ST}", sys.argv[3]))' cardinal $1 $ST; }
  lc=$(echo $ST | tr A-Z a-z)
  AREA=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["forest_area_ha"])' $B/runs/trkB_fc_$lc/aoi/aoi_ext.json)
  mkdir -p $B/out/fia_curves_fix_$ST
  Rscript engines/fia_curves/yc_project.R --state $ST --membership $(p membership) --fits $(p fits) --shares $(p shares) --csi $(p csi) --beta $(p beta) --counties "" --area_mode design --design_area_ha $AREA --scenarios config/scenarios/trkB_nohv_only_2026-12-09.yml --climate baseline --horizon 50 --out $B/out/fia_curves_fix_$ST/yc_nohv.csv && echo OK $ST || echo FAIL $ST
done

