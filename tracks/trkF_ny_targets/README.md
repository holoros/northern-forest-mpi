# Track F: New York statewide targets from the public FIADB

New York as a seventh state needs the same EVALIDator-equivalent statewide targets as the six scored states. They are computed here from the public FIA DataMart tables (downloaded 4 December 2026), with the same two independent code paths used for the six states (`evalidator_targets.R`, data.table; `evalidator_pathB.py`, pandas). Evaluations are the 2024 ones (EVALID 362401 for stock and area, 362403 for growth, mortality and removals).

| Quantity | Value | Unit |
|---|---|---|
| Stock, aboveground live biomass (snum 10 definition, no foliage) | 1,225.83 | Tg |
| Gross growth | 34.22 | Tg yr-1 |
| Mortality | 12.79 | Tg yr-1 |
| Net growth | 21.44 | Tg yr-1 |
| Removals | 7.01 | Tg yr-1 |
| Forest area | 7.50 | Mha |

Paths A and B agree to better than 1e-6 on every quantity. The pinned EVALIDator web values used to gate the six states were not obtained for New York, so the 1% comparison to EVALIDator is not made; the targets are FIADB-computed under the same definitions that passed that gate in the six other states.

Not done: pair and fold construction, engine runs and scoring for New York. The six-state scoring is frozen, so a New York run would be reported as a post hoc seventh state.
