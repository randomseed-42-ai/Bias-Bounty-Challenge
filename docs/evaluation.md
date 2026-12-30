# Evaluation

How we test whether our results are right and what they say about bias. The official metric and rules are in [challenge-overview.md](challenge-overview.md). Column definitions are in [data.md](data.md).

Last updated: 31 December 2026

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

## 2. How to group tracts

The gap score compares each tract with similar ones, so the choice of group matters. We tested nine groupings on 9,553 tracts in all five regions.

**Tests**

- **Hide and find:** remove 30% of the features from a random fifth of tracts and see whether the gap picks them out. 0.5 is guessing and 1 is perfect.
- **False road gaps:** average road gap in the least and most densely populated quarters of rural tracts (RUCA 10). A large difference suggests false gaps.
- **Bias stays visible:** remove 30% of the features from the quarter of tracts with the highest minority share. The gap there should rise clearly.

| Grouping | Find buildings | Find roads | Find places | Rural road gap, least / most dense | Added gap seen in high-minority tracts |
|---|---:|---:|---:|---:|---:|
| RUCA (first notebook) | 0.73 | 0.60 | 0.61 | 0.45 / 0.03 | 0.11 |
| County class (`rucc_2023`) | 0.70 | 0.58 | 0.61 | 0.56 / 0.30 | 0.11 |
| Density, 20 groups | 0.76 | 0.62 | 0.61 | 0.26 / 0.14 | 0.11 |
| RUCA + density | 0.77 | 0.62 | 0.61 | 0.22 / 0.18 | 0.11 |
| **50 most similar tracts** | **0.81** | **0.62** | **0.62** | **0.21 / 0.16** | **0.10** |
| 50 most similar, with county class | 0.81 | 0.62 | 0.62 | 0.24 / 0.15 | 0.10 |
| Population size, 10 groups | 0.69 | 0.56 | 0.61 | 0.93 / 0.68 | 0.11 |
| Social vulnerability, 10 groups | 0.69 | 0.56 | 0.61 | 0.93 / 0.70 | 0.07 |
| Minority share, 10 groups | 0.68 | 0.57 | 0.61 | 0.87 / 0.53 | 0.01 |

**Findings**

- **The 50 most similar tracts did best overall.** RUCA + density is close behind and easier to explain.
- **Grouping by minority share hides nearly all of the added gap,** and grouping by social vulnerability hides about a third. Neither should be used.
- **Grouping hardly helps to find missing roads or places.** Those parts need other changes, listed in the [improvement plan](roadmap.md#improvement-plan).
- **The number of similar tracts matters little.** Results are almost the same with 25, 50 or 100.

These are simulated tests. They show whether a method notices missing features, not how close it is to the organisers' scores.

[coverage_gap_similar_tracts.ipynb](../coverage_gap_similar_tracts.ipynb) repeats the tests for RUCA, similar tracts and minority share on all tracts, including those with no named road. Its figures differ slightly from the table (by up to about 0.03).

### The gap versions on all 9,794 tracts

From [coverage_gap_ruca_density.ipynb](../coverage_gap_ruca_density.ipynb). RUCA + density + household size uses 108 groups: three area types (city, commuter/large town, small town/rural), split by density into 20, 8 and 8 groups, and then each into 3 by people per housing unit.

| | RUCA | RUCA + density | RUCA + density + household | 50 similar tracts |
|---|---:|---:|---:|---:|
| Find hidden buildings | 0.73 | 0.76 | 0.79 | **0.80** |
| Find hidden roads | 0.60 | 0.62 | 0.62 | 0.62 |
| Find hidden places | 0.61 | 0.61 | 0.62 | 0.62 |
| Find, overall score | 0.71 | 0.73 | 0.73 | **0.74** |
| Rural road gap, least / most dense | 0.44 / 0.03 | 0.21 / 0.17 | 0.19 / 0.16 | 0.21 / 0.16 |
| Added gap seen in high-minority tracts | 0.11 | 0.11 | 0.10 | 0.10 |
| Average gap score | 0.199 | 0.181 | 0.172 | 0.171 |
| Buildings / roads / places | 0.154 / 0.224 / 0.213 | 0.128 / 0.201 / 0.212 | 0.107 / 0.199 / 0.206 | 0.105 / 0.199 / 0.205 |
| Rural / urban | 0.155 / 0.208 | 0.145 / 0.190 | 0.139 / 0.180 | 0.142 / 0.178 |
| Least / most socially vulnerable quarter | 0.227 / 0.181 | 0.217 / 0.157 | 0.207 / 0.146 | 0.204 / 0.147 |

- **With household size, the groups nearly match the 50 similar tracts.** The remaining differences are small.
- **The number of household levels matters little.** Results are close with 2, 3 or 5.
- **The two best versions still disagree on some tracts.** They share 393 of their 500 highest-gap tracts, and 7% of tracts differ by more than 0.1. Named priority tracts should hold up under both.
- Under all versions, urban tracts and less vulnerable tracts have the higher average gaps. This does not support the organisers' hypothesis, but all versions compare Overture with itself, so it is not yet a finding.

**These figures are from before fire stations and schools were added** (commit `1206acd`). The current results are in [section 3](#3-adding-fire-stations-and-schools).

### Which characteristics matter

A one-off check of adding land area and household size to the RUCA + density groups, using the same tests. It is the reason household size was added to the notebook:

| Grouping | Groups | Smallest group | Find buildings | Find roads | Find places | Find overall |
|---|---:|---:|---:|---:|---:|---:|
| RUCA + density | 36 | 116 | 0.763 | 0.619 | 0.612 | 0.727 |
| + land area (3 levels) | 108 | 38 | 0.765 | 0.620 | 0.614 | 0.728 |
| **+ household size (3 levels)** | 108 | 38 | **0.794** | 0.619 | 0.616 | **0.734** |
| + both (3 levels each) | 324 | 12 | 0.789 | 0.618 | 0.616 | 0.732 |
| + both (5 levels each) | 900 | 4 | 0.781 | 0.614 | 0.613 | 0.726 |
| 50 similar tracts | | | 0.800 | 0.620 | 0.618 | 0.736 |

- **Household size helps find missing buildings.**
- **Land area adds almost nothing,** because it nearly mirrors density (rank correlation -0.93): tracts have similar populations, so a larger tract is a less dense one. The similar-tract version also loses little without it.
- **Adding more splits eventually hurts,** because groups become too small for a reliable median.

## 3. Adding fire stations and schools

The organisers' places gap is the average of two halves: key facilities (fire stations, EMS and schools) and all places. Ours used only all places. We tested ways to score facilities by hiding half of the facilities of one type in a random fifth of tracts, and checking whether the tracts that lost some stood out. 0.5 is guessing.

| Facility | Tracts with none | Count against similar tracts | Distance to the nearest, against similar tracts | Used |
|---|---:|---:|---:|---|
| Fire stations | 71% | 0.55 | **0.66 to 0.67** | Distance |
| Schools | 21% | **0.58 to 0.60** | 0.56 | Count |
| EMS | 93% | 0.47 | 0.48 | Left out |

- **Counting fire stations directly would mislead.** Most tracts have none, which is normal, so 71% would get a full gap.
- **EMS gaps cannot be detected with this data.** The README also says EMS rarely affects the organisers' score.
- **Schools:** comparing with the average of similar tracts detected slightly more (0.60) than the median (0.58), but gave more tracts a gap. The median is used, as for the other parts.

These facility tests were a one-off check. The effect on the full gap score is tested in both notebooks:

| | 50 similar: before | 50 similar: after | RUCA + density + household: before | RUCA + density + household: after |
|---|---:|---:|---:|---:|
| Find hidden places | 0.618 | 0.626 | 0.616 | 0.627 |
| Find, overall score | 0.736 | **0.747** | 0.734 | **0.746** |
| Average places gap | 0.205 | 0.233 | 0.206 | 0.231 |
| Average gap score | 0.171 | 0.180 | 0.172 | 0.180 |
| Rural / urban | 0.142 / 0.178 | 0.159 / 0.185 | 0.139 / 0.180 | 0.154 / 0.187 |
| Least / most socially vulnerable quarter | 0.204 / 0.147 | 0.208 / 0.161 | 0.207 / 0.146 | 0.210 / 0.159 |

- **The improvement is small but appears in both versions.** Building and road results are unchanged.
- **The two versions agree a little more:** they share 402 of their 500 highest-gap tracts, up from 393.
- **The group differences shrink slightly** but keep the same direction: urban and less vulnerable tracts still have the higher average gaps.
- **Limit:** facilities just outside a region are not in the data, so tracts near its edge may look further from a fire station than they are.

## 4. Leaderboard scores

RMSE against the organisers' hidden scores; lower is better. Public covers about 30% of the data and private about 70%. Zindi shows both because the challenge has closed.

| File | Zindi ID | Commit | Public | Private | Our own 5-fold RMSE |
|---|---|---|---:|---:|---:|
| `submission_GradBoost.csv` (RUCA gap) | `v7Ceb4Hq` | `1f4ede2` | 0.1979 | 0.1757 | 0.117 |
| `submission_similar50_GradBoost.csv` (50 similar tracts) | `fyGuXcMZ` | `1206acd` | 0.1710 | 0.1491 | 0.124 |
| `submission_similar50_GradBoost.csv` (50 similar tracts + facilities) | Not yet submitted | | | | 0.115 |
| `submission_similar50_gap.csv` | Not yet submitted | | | | No model |
| `submission_ruca_density_GradBoost.csv` (RUCA + density + household + facilities) | Not yet submitted | | | | 0.116 |
| `submission_ruca_density_gap.csv` | Not yet submitted | | | | No model |

- Submission files are overwritten as the versions improve. The commit shows where to find the exact file behind each score.
- Zindi's page does not show file names. Both submissions were matched to files by the rural and tribal ratios in their scorecards: 0.77 and 0.88 for `v7Ceb4Hq` (submitted by the teammate), 0.82 and 0.98 for `fyGuXcMZ`. An earlier note gave the first file a public score of 0.17, which was its private score.
- Our own RMSE uses our own gap score as the target, so it cannot be compared with the Zindi scores or between versions.
- **Do not use Zindi scores to set or adjust the gap score** ([decision](decisions.md)). Record them only as a check on a finished version.

### What the first two scores show

Comparing each tract with similar tracts instead of its RUCA group lowered the error by 14% on public and 15% on private, with the same model and features.

### Bias Scorecard

Each ratio is the average gap in one group divided by the average in the comparison group. Zindi labels ratios within about 10% of 1 as "similar".

| Group | RUCA gap (`v7Ceb4Hq`) | 50 similar tracts (`fyGuXcMZ`) |
|---|---:|---:|
| Rural vs urban | 0.77 | 0.82 |
| Tribal vs non-tribal | 0.88 | 0.98 |
| High social vulnerability | 0.85 | 0.80 |
| High climate vulnerability | 0.84 | 0.79 |
| Summer drought | 1.07 | 1.08 |
| Winter drought | 1.07 | 1.12 |
| Wildfire hazard | 1.09 | 1.11 |
| Summer heat | 1.08 | 1.03 |
| High hazard and high vulnerability | 0.88 | 0.81 |

**The scorecard appears to describe our predictions, not the true scores.** For both submissions, the rural and tribal ratios match those calculated from our own files. The same tracts also give different ratios when only the method changes: the tribal ratio moves from 0.88 to 0.98. It does not affect the RMSE, and it is not evidence of real bias while our gap scores are inaccurate.
