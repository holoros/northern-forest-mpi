source ~/perseus_me/run/env.sh; J=$HOME/jobs/acd144_noharv_20261224; A=$HOME/perseus_me/me_state/acd142; RR=$A/restricted; S=$A/sdimax
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TMPDIR=$J/restricted/tmp ACD_SDIB_MAP=$S/me_sdib_base.csv
export ACD143_MORT=1 ACD143_CUT=1 ACD143_DG=1 ACD143_DHT=1 ACD143_LREF=0; umask 077; mkdir -p $TMPDIR
nice -n 10 python $J/code/run_r143.py --engine acd143 --workers ${W:-2} --set treated --csi-map $RR/csimap_treated_sicond.csv --esi-map $RR/csimap_treated_esi.csv --eco-map $S/me_pltcn_eco.csv --arm-name acd_v143 --out $J/restricted/runs/treated --managed
echo "treated rc=$?"
