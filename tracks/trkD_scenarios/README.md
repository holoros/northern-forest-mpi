# Track D: no harvest and 2.0% per year scenarios

Code and aggregate results behind the scenario section of the technical report.

FVS (default and recalibrated arms) ran on 30,400 equal area stands in six states from 2000 to 2100, with a literal 2.0% of forest area harvested per year (20% per decade, cycles 2010 to 2090) and the harvest choice module picking stands. Realized area cut was 1.996 to 2.004% per year. Every stand returned code 10 with 11 summary rows and no error lines. `results/state_by_year_totals.csv` holds state by year volumes, removals and area cut; `results/qa_summary.csv` holds the run checks.

CBM-CFS3 (gated, FVS curves) and CEM ran 50 years; the CBM engine with Gompertz curves ran in Michigan, Minnesota and Wisconsin on a horizon labeled 2100. `results/trackB_scenario_summary.csv` gives start, end and change per engine, state and scenario. Units differ: CBM is aboveground live carbon in TgC, CEM is Tg dry biomass (stored in the same column name), and FVS is stem volume in Mm3 in the other tables. Compare relative changes only.

Status labels: every CBM gate verdict is a fail (`results/trackB_gate_verdicts_all.csv`), so CBM and CEM scenario outputs are demonstration only. In the CBM engine with FVS curves the 2.0% scenario removed only 20 and 22 TgC in Maine and Minnesota, so the harvest did not apply there and those two results are excluded. CEM gate verdicts were not among the files read.

Not included: stand level schedules and run logs (stand identifiers), LANDIS-II scenarios, and any plot coordinates. The harvest choice ranking is the in sample M1 ranking and stands carry equal area weights.
