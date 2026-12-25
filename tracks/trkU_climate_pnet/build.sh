#!/bin/bash
# Build the PATCH-F cohort library inside the registered image against the runtime tree (rt) dlls. Output: patchF/out/Landis.Library.PnETCohorts-v2.dll
L=/fs/scratch/PUOM0008/crsfaaron/landis2; P=$L/pnet_succ; W=$P/libsrc/patchF
export APPTAINERENV_DOTNET_CLI_HOME=$P/dnhome APPTAINERENV_NUGET_PACKAGES=$W/nuget APPTAINERENV_DOTNET_CLI_TELEMETRY_OPTOUT=1 APPTAINERENV_DOTNET_NOLOGO=1
apptainer exec --bind $P/rt:/bin/LANDIS_Linux/build --bind /fs/scratch/PUOM0008:/fs/scratch/PUOM0008 --pwd $W/src $L/images/landis-ii_v8_allext_v1.0.sif \
  dotnet build Library-PnET-Cohort.csproj -c Release -o $W/out 2>&1 | tail -25
ls -la $W/out/*.dll 2>/dev/null; md5sum $W/out/Landis.Library.PnETCohorts-v2.dll 2>/dev/null; echo BUILD_DONE
