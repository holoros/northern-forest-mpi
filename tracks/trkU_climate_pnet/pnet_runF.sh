#!/bin/bash
# Run LANDIS-II v8 (registered image landis-ii_v8_allext_v1.0.sif, md5 7c255eedb76f248e4386f184e2d70dbe) with PnET-Succession 6.0.3
# Registered patched Landis.Console.dll and Landis.Utilities.dll (landis2/patches) are in rt/Release.
# (Extension-PnET-Succession commit 5e7e5f95, built against Support-Library-Dlls-v8 commit f8178b2a) via the runtime tree rt/.
# Usage: pnet_run.sh <run_dir> <scenario_file>
L=/fs/scratch/PUOM0008/crsfaaron/landis2; SIF=$L/images/landis-ii_v8_allext_v1.0.sif; RT=$L/pnet_succ/rtF
cd "$1" && apptainer exec --bind $RT:/bin/LANDIS_Linux/build --bind /fs/scratch/PUOM0008:/fs/scratch/PUOM0008 --pwd "$1" $SIF \
  dotnet /bin/LANDIS_Linux/build/Release/Landis.Console.dll "$2"
