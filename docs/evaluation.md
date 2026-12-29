# Evaluation

How we test whether our results are right and what they say about bias. The official metric and rules are in [challenge-overview.md](challenge-overview.md). Column definitions are in [data.md](data.md).

Last updated: 29 December 2026

## 1. Bias test plan

**Status:** planned. It depends on the improved gap score described in [roadmap.md](roadmap.md).

### Question

Do the communities most exposed to climate hazards, or most vulnerable to them, have larger map coverage gaps than otherwise similar communities?

### Data

| Side | What it shows | Source |
|---|---|---|
| Coverage gap | How much is probably missing from Overture | Our gap score |
| Wildfire occurrence | Large fires, burned area and fires started | `mtbs_`, `nifc_`, `usgs_`, `fod_` columns |
| Drought occurrence | Severity and frequency, mainly 2015-2023 | `usdm_`, `pmdi_`, `spi` columns |
| Heat occurrence | Hot days, heat waves and trends | `epht_`, `gehe_`, `hwd_`, `uhe_` columns |
| Vulnerability | Social and climate vulnerability, tribal areas, urban/rural | `svi_`, `cvi_`, `tribal_`, `ruca_` columns |

The `usfs_` and `carbonplan_` columns are modelled wildfire risk, not recorded fires. Report them separately.

Recorded hazards by region:

| Region | Scored tracts | Tracts with a large wildfire since 1984 | Summer drought index, median (0-500) | Days above 30°C WBGT per year, median |
|---|---:|---:|---:|---:|
| Eastern Washington | 415 | 35% | 114 | 0.0 |
| Northern California | 591 | 24% | 216 | 0.4 |
| Eastern Oklahoma | 1,192 | 19% | 63 | 4.4 |
| Maricopa | 1,593 | 10% | 176 | 22.3 |
| South-Central Texas | 6,003 | 4% | 85 | 5.8 |

Columns used: `mtbs_wildfire_ever`, `usdm_summer_dsci` and `gehe_wbgt30_days_mean`.

### Method

1. Compare gaps in tracts with high and low exposure, for each hazard.
2. Compare like with like: control for population density, land area and region.
3. Check whether the difference is larger in socially vulnerable or tribal communities.
4. Repeat for each component (buildings, roads, POIs), since a single average can hide opposite patterns.
5. Repeat with more than one version of the gap score. Report a finding only if it holds across them.

### Limits

- **A pattern is not proof.** The results can show that gaps and exposure go together, not that one causes the other or that anyone intended it.
- **The current gap score could create false bias.** It overstates road gaps in sparsely populated tracts, which is also where large wildfires happen: 32% of the least densely populated quarter of tracts had one, against 0% of the most densely populated quarter (four regions, excluding Eastern Washington).
- **Some hazards are not covered.** There is no data on floods, hurricanes or tornadoes.
- **Harm is not covered.** There is no tract-level data on deaths, damage or emergency response.
- **Not all hazard data is tract-level.** The `hwd_` and `pmdi_` values are the same for every tract in a county, which hides differences within it.
- **`epht_` heat days are relative.** They count days above a 95th percentile threshold, so do not use them to compare how hot regions are. Use the `gehe_` columns, which have fixed temperature limits.

Additional public data, such as disaster declarations, may be used for the Best Bias Discovery prize only.

The checks planned for new versions of the gap score are in the [improvement plan](roadmap.md#4-how-we-check-progress).

## Leaderboard scores

RMSE against the organisers' hidden scores; lower is better. The public score covers about 30% of the data.

| Recorded | File | Public score | Our own 5-fold RMSE |
|---|---|---:|---:|
| 29 December 2026 | `submission_GradBoost.csv` | 0.17 | 0.117 |

The two figures use different targets: the public score uses the organisers' scores, and ours uses the notebook's derived gap.
