#!/bin/bash
# usage: sbatch-run with ST env. Gate (2 cycles, rate 0.10), no_harvest (10 cycles), h2pct (10 cycles, rate 0.10 = 2.0 pct/yr, county multiplier flag removed).
set +u; module purge; module load gcc/12.3.0 R/4.4.0 proj/9.2.1 gdal/3.7.3 geos/3.12.0; set -u
W=/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208; REPO=$W/repo
export R_LIBS=${HOME}/R/cardinal_libs/4.4.0:${HOME}/R/cardinal_libs:${HOME}/R/x86_64-pc-linux-gnu-library/4.4 FIA_DATA_DIR=/users/PUOM0008/crsfaaron/fia_data
export ENGINE_SRC=/fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/cem/engine_fix2 ST=$ST COUNTIES= ADAPTER_DIR=$REPO/engines/cem CPUS=${SLURM_CPUS_PER_TASK:-8}
unset R_LIBS_USER
case $ST in ME) DON=ME,NH,VT,NY,MA,CT,RI;; NH) DON=NH,ME,VT,MA,CT;; VT) DON=VT,NH,NY,MA,ME;; WI) DON=WI,MN,MI,IA,IL;; MN) DON=MN,WI,MI,IA;; MI) DON=MI,WI,MN,OH,IN;; esac
O=$W/cem/$ST; mkdir -p $O; cd $REPO
rm -rf $O/runs
RUN=$O/runs/gate TAG=gate MODE=gate HARV_RATE=0.10 RCP=4.5 CYCLES=2 bash engines/cem/run_cem.sh
RUN=$O/runs/no_harvest TAG=no_harvest MODE=scenario HARV_RATE=0 RCP= CYCLES=10 bash engines/cem/run_cem.sh
RUN=$O/runs/h2pct TAG=h2pct MODE=scenario HARV_RATE=0.10 RCP= CYCLES=10 bash $W/scripts/run_cem_h2pct.sh
G=$(ls -d $O/runs/gate/output/${ST}_*_gate)/per_plot_projections.rds
SA="no_harvest:baseline=$(ls -d $O/runs/no_harvest/output/${ST}_*_no_harvest)/per_plot_projections.rds;h2pct:baseline=$(ls -d $O/runs/h2pct/output/${ST}_*_h2pct)/per_plot_projections.rds"
Rscript engines/cem/convert_cem.R --state $ST --fia_dir $FIA_DATA_DIR --work /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/cem/work --donors $DON --eval_year 2024 --counties "" \
  --aoi_id trkB_$(echo $ST | tr A-Z a-z) --arm engine_fix2 --run_id trkB_20261208 --config_md5 h2pct_20261208 --archive $G --out $O/conv --scen_archives "$SA"
echo CEMDONE $ST $(date -Is)
