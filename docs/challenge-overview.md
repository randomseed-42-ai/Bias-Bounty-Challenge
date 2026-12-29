# Bias Bounty Mapping Equity Challenge: Overview

Source: [Zindi challenge page](https://zindi.world/competitions/bias-bounty-mapping-equity-challenge) and the [dataset README](https://source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge), read on 27 December 2026. The datasets are documented separately.

## 1. The challenge

Emergency dispatch, evacuation routing and disaster relief all rely on open map data, but that data is more complete in some places than in others. The challenge asks:

> Are the communities most vulnerable to climate risk also the least well-mapped?

The organisers' hypothesis is that they are. The challenge tests this on Overture Maps, an open map dataset, across five U.S. regions:

| Region | Main climate hazard | Scored Census tracts |
|---|---|---:|
| Maricopa County, Arizona | Heat and drought | 1,593 |
| Northern California fire corridor | Wildfire | 591 |
| Eastern Oklahoma tribal statistical areas | Drought and heat | 1,192 |
| South-Central Texas (I-35/I-37) | Heat and drought | 6,003 |
| Eastern Washington (Columbia Basin, Yakima to Spokane) | Wildfire and drought | 415 |
| **Total** | | **9,794** |

**Note on Eastern Washington:** the dataset README says this region was added on 8 September 2026 and counts its 415 tracts as scored. The Zindi page lists only the other four regions, which total 9,379 tracts, but Zindi's `SampleSubmission.csv` includes Eastern Washington, so a submission needs all 9,794.

Humane Intelligence and Radiant Earth are the partners, with support from the Heising-Simons Foundation. The challenge ran on Zindi from 28 August to 31 October 2026, with a prize pool of $10,000.

## 2. Objective

**Estimate a coverage gap score between 0 and 1 for every scored Census tract**, where 0 means Overture Maps covers the tract fully and 1 means it has no coverage.

The organisers built the reference scores from three components:

| Component | What is compared |
|---|---|
| Road network gap | Overture road length against Census TIGER/Line roads, for major named-highway classes only |
| Building footprint gap | Overture building counts against Microsoft US Building Footprints |
| Points of interest (POI) gap | The mean of two halves: (a) fire stations, EMS stations and schools against USGS National Map counts; (b) all Overture places against Census County Business Patterns establishment counts |

A tract's reference score is the mean of the components that are defined for it. A component is undefined, and left out of the mean, when the tract has nothing to compare against, such as no named highway. At least one component is undefined in 21% to 55% of tracts, depending on the region (figures published for the original four regions only).

**Key restriction:** this method is published for context only. Some reference layers were removed from the participant data, and participants must not use them, or copies obtained elsewhere, to recreate or approximate the reference scores. The gap therefore has to be estimated from the data provided.

## 3. Evaluation criteria

### 3.1 Leaderboard: prediction accuracy

Submissions are ranked by **Root Mean Squared Error (RMSE)** against the reference scores. Lower is better.

$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2}$$

Here $\hat{y}_i$ is the submitted score for tract $i$, $y_i$ is the reference score, and $n$ is the number of tracts evaluated.

- **Public leaderboard:** about 30% of the test data, visible during the challenge.
- **Private leaderboard:** the remaining 70%, revealed at close. This decides the final ranking.
- **Final selection:** each participant or team chooses two submissions for private scoring. The better one counts.

Prizes are $4,500, $2,500 and $1,500 for first, second and third place.

### 3.2 Bias Scorecard: equity (not ranked)

Each submission also receives an automatic Bias Scorecard, which asks "accurate for whom?" It does not affect the ranking, but participants are encouraged to discuss it in their writeup.

- **Metrics:** Coverage Disparity Ratio, POI Desert Index, Emergency Access Gap, Road Network Equity Ratio and Climate-Justice Composite.
- **Groups compared:** urban/rural, social vulnerability (SVI), climate vulnerability (CVI), tribal/non-tribal, and exposure to heat, wildfire and drought.

The challenge page does not give formulas for these metrics.

### 3.3 Special prizes: methodology writeup

Both prizes are judged from a written methodology submitted through a form, and neither requires a separate leaderboard submission.

**Best Bias Discovery ($1,000)** rewards a coverage gap pattern that the Bias Scorecard does not surface.

| Criterion | Weight | What judges look for |
|---|---:|---|
| Impact | 30% | Concrete consequences for emergency dispatch, evacuation or disaster relief, specific to the people and places involved |
| Novelty | 25% | A pattern outside the scorecard's fixed metrics and groups |
| Evidence | 25% | Named tracts or areas, sound comparisons and a quantified disparity |
| Reproducibility | 20% | Judges can reproduce the finding from the challenge data and documented sources |

**Best Documentation ($500)** rewards the clearest, most reproducible writeup. It should cover data sources, how each component was computed, any alternative weightings, and edge cases such as tracts with no population, mostly water or no Overture data.

## 4. Submission requirements and key rules

- **Format:** a CSV with each tract's GEOID and coverage gap score, following the sample submission file. Every included column must be fully filled in. `SampleSubmission.csv` has 17 columns:

  | Column | Content | Required |
  |---|---|---|
  | `GEOID` | Census tract ID | Yes |
  | `coverage_gap_score` | Overall coverage gap score, 0 to 1 | Yes |
  | `region` | Region name | Optional |
  | `transport_gap`, `building_gap`, `poi_gap` | Gap for each component | Optional |
  | `poi_gap_fire`, `poi_gap_ems`, `poi_gap_schools`, `poi_gap_cbp` | Parts of the POI gap: fire stations, emergency medical services, schools, and all places against business counts | Optional |
  | `transport_defined`, `building_defined`, `poi_defined`, `poi_defined_*` | Whether each gap could be measured. A gap of 0 with `False` means "nothing to compare", not "fully mapped" | Optional |

- **GEOID:** read it as text. Reading it as a number drops Maricopa's leading zero and breaks joins.
- **Limits:** 10 submissions per day, 300 in total, and up to 4 people per team.
- **Data:** only the provided datasets may be used for the scored submission. Additional public, openly licensed data is allowed for Best Bias Discovery only.
- **Overture release:** all Overture layers are fixed to release `2026-08-19.0` (19 August 2026). Treat this as the cut-off for Overture data: use the supplied files and no earlier or later release, because scores computed on another release will not match the reference. The cut-off applies to Overture only; the other datasets have their own dates.
- **Tools:** open-source tools and openly available pre-trained models are allowed. AutoML and paid services are not. AI coding assistants may help with development, but the solution must run without them.
- **Code review:** the top 10 have 48 hours to submit code that reproduces their score, so random seeds must be set.
