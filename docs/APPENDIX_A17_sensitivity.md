# Appendix A.17 (24 December 2026). Sensitivity of the ensemble to membership and scoring choices

Every number below is read from ensemble_leave_one_out_cemv3.csv, rows_R3_acd143_loo_cemv3.csv, stress_all_cemv3.csv, stress2_all_cemv3.csv or data/fig1_scorecard_v5b.csv (all under tracks/trkT_cemv3_r3_loo/ except the last). CEM v3 engine, rule set a, common basis, 1,000 bootstrap draws (seed 20261103).

**Leave one member out.** The state ensemble was recomputed with each member removed in turn. Removing default FVS lowered the ensemble most in Maine, New Hampshire and the Lake States, and without it the ensemble fell below the best fully scored single model in every state with a fully scored ensemble (Table A17.1). On the AcadianGY 14.3 basis the Maine ensemble without FVS was 69.6 (66.8 to 72.2) against 76.03 with all members.

Table A17.1. Ensemble score with all members and without default FVS, and the best fully scored single model (95% interval).

| State | Ensemble | Ensemble without default FVS | Best single model | Gap (points) |
|---|---|---|---|---|
| Maine | 75.4 (72.6 to 78.0) | 67.5 (64.5 to 69.5) | OSM 76.0 (73.2 to 78.6) | 8.6 |
| Michigan | 88.3 (85.1 to 90.4) | 79.6 (76.5 to 82.2) | CBM-CFS3 with FVS curves 85.7 (82.4 to 87.1) | 6.1 |
| Wisconsin | 86.2 (84.3 to 87.9) | 79.8 (77.3 to 80.9) | LANDIS-II 83.8 (78.7 to 86.8) | 4.0 |
| Minnesota | 82.0 (77.8 to 84.6) | 64.6 (60.1 to 67.0) | CBM-CFS3 with FVS curves 76.8 (70.8 to 81.0) | 12.2 |

**Scoring alternatives.** Each state was rescored under 16 or 17 alternatives to the registered scoring choices: three quantities on cut plots, the registered treated subset, the age reset curve rule, the shared realism view, a 30 chain minimum, scoring by domain, two ensemble rules for curve engines on cut plots, the error at which a component scores zero set to 0.25 or 1.0 in place of 0.5, two Dirichlet weightings of the pillars, two cutoffs for the CEM treated donor rule, the plot-based ensemble and the median ensemble (Table A17.2). Four to six alternatives per state changed no score and are not evidence of robustness: the age reset curve rule for single models and for the ensemble equals the settings the scorecard already uses, the two donor rule cutoffs (0.25 and 0.75) leave CEM out of the ensemble harvest score because its treated match share is 0.05 to 0.09, and the 30 chain minimum changes nothing where chains are plentiful.

Table A17.2. Ensemble score and its range over the scoring alternatives.

| State | Ensemble | Lowest | Highest | Alternatives |
|---|---|---|---|---|
| Maine | 75.4 | 52.7 | 86.8 | 17 |
| New Hampshire | 78.3 | 56.6 | 89.2 | 16 |
| Vermont | 72.7 | 50.2 | 86.4 | 16 |
| Michigan | 88.3 | 69.6 | 92.6 | 16 |
| Wisconsin | 86.2 | 64.7 | 91.5 | 16 |
| Minnesota | 82.0 | 64.2 | 89.6 | 16 |

The lowest value came from the zero error set to 0.25 in the Northeast and from the plot-based ensemble in the Lake States, and the highest from the zero error set to 1.0 in every state. Among fully scored models, and over the alternatives that rescore every model, the ensemble stayed first in 12 of 14 alternatives in Michigan, 13 of 14 in Wisconsin and 14 of 14 in Minnesota, and in 5 of 15 in Maine, where OSM was first in the other 10.

**Supplementary alternatives.** Because those settings could not change a score, the opposite settings were run: the level curve rule for single models, curve engines dropped from the ensemble harvest score, the level rule for single models and the ensemble together, and CEM admitted to the ensemble harvest score (Table A17.3). Every ensemble value falls inside the range in Table A17.2. The ensemble stayed first among fully scored models in Michigan, Wisconsin and Minnesota in all four cases, by 0.1 point over LANDIS-II in Wisconsin with the level rule applied to the ensemble, and in Maine it passed OSM (76.0) only with CEM admitted. The level rule lowered the CBM-CFS3 with FVS curves row by 12.1 points in Maine, 13.5 in Michigan, 15.8 in Wisconsin and 7.5 in Minnesota.

Table A17.3. Ensemble score under the supplementary alternatives.

| State | Scorecard | Level rule, single models | Curves out of ensemble harvest score | Level rule, models and ensemble | CEM admitted |
|---|---|---|---|---|---|
| Maine | 75.4 | 75.4 | 75.0 | 74.5 | 76.3 |
| New Hampshire | 78.3 | 78.3 | 80.1 | 83.7 | 81.0 |
| Vermont | 72.7 | 72.7 | 83.5 | 80.9 | 75.4 |
| Michigan | 88.3 | 88.3 | 92.4 | 91.4 | 89.8 |
| Wisconsin | 86.2 | 86.2 | 87.0 | 83.9 | 86.9 |
| Minnesota | 82.0 | 82.0 | 82.3 | 76.6 | 81.5 |
