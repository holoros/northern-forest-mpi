# FCCL scenario infrastructure (FVS-NE, Maine)

Status: infrastructure test only. These are not FCCL results.

Purpose: build the machinery to run the seven management arms of Table 1 of the March 2023 Forest Carbon for Commercial Landowners report (Appendices PDF, pp. 7 to 9) in FVS, so the same stand frame can later take Erin Simons-Legaard's LANDIS FCCL-II management scenarios.

Arms: NOHARV, BAU, CONTCOV, REGSHELT, IRRGAP, CCPLANT, CCNAT. Seven 10-yr cycles, rounded to the nearest decade (ties up). Removals are stem proportions through ThinDBH efficiency, with ThinBBA residual 0 for clearcuts. Same-cycle removals combine as 1-(1-a)(1-b).

Assumptions and omissions are flagged per arm in the generator: planted density 700 red spruce per acre is ASSUMED; precommercial thinning at yr 25, herbicide, gap cleaning and fir prioritization are OMITTED.

Depends on the FVS scenario helpers (gen_scenarios.py) and the six-state FVS grid inputs from the PERSEUS UM multi-model work (Mike Premer), which are not included here. The Maine run reads the grid's frame.csv and FVS_Data.db; plot identifiers are not written to outputs.

Run: host ifm-kershaw (firebreather), Python 3.9.2, FVS-NE/LS build 9c99ff1 recalibrated arm, run through fbq with 4 threads. Maine: 3,228 stands x 7 arms = 22,596 runs, 22,596 with return code 10 (normal exit) and 0 error lines, 2,556 s wall.

Script md5: fccl_gen.py 3d3513129ddf4ec899f988f9ca2fe5e0; run_fccl.py 0efc0cbcd56782d52d8af37c4381735c; run_fccl_me.py 07ba86c04d0a8e58ff326a6c4ec4ff5f.

Not included: inputs, outputs, plot-level records. Zenodo: not applicable, infrastructure test, not citable output.
