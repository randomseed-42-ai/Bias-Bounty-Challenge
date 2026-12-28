# Notebook Review: Points to Watch For

Review of `AMLAI_coverage_gap_v3.ipynb`, the team's first version of the coverage gap analysis. It lists what to keep in mind when using the results and what to change in the next version.

**Progress:** sections 1 to 7 reviewed; section 8 remaining. Last updated 29 December 2026.

"Gap score" below means the notebook's stand-in score, not the organisers' true score, which was not released.

## Most important points

1. **The gap score does not measure missing map data directly.** It measures whether a tract has less mapped than similar tracts, so places that really have fewer roads or shops also get a gap.
2. **Do not report that urban areas are mapped worse than rural areas.** The result reverses when the benchmark changes.
3. **Eastern Washington is missing.** Its 415 tracts are in the submission file but not in the notebook.

The first point is the main open problem. The evidence and ideas to test are in [roadmap.md](roadmap.md).

## Section 1: Loading the data

| Point | Why it matters | Action |
|---|---|---|
| Eastern Washington is not loaded | 415 of the 9,794 tracts to score have no results | Add `eastern-wa` to `REGIONS` |
| The data dictionary uses Northern California only | Its missing-value figures do not hold for other regions | Recalculate across all five regions |
| The data dictionary has no column meanings | Names and types alone do not explain a column | Use [data.md](data.md) |

## Section 2: Building the Overture features

| Point | Why it matters | Action |
|---|---|---|
| The school filter is too broad | It matches any category containing "school", including preschools, dance schools and driving schools. Nearly half of the matches listed for Northern California are types the organisers do not count | Use the exact categories in the dataset README |
| The EMS filter is too broad | It includes emergency rooms and emergency medicine. One Houston-area tract has 80 "EMS" places | Use `ambulance_and_ems_services` only |
| Fire, EMS and school counts are not used in the gap score | They make up half of the organisers' POI component | Add them to the POI component |
| Each road segment is credited to one tract, by its midpoint | Segments crossing several tracts are counted in only one, which matters most for small urban tracts | Cut roads at tract boundaries |
| `ov_all_road_km` is not all roads | The supplied roads file already leaves out service roads and paths | Describe it as "drivable roads" |

## Section 3: Building the gap score

| Point | Why it matters | Action |
|---|---|---|
| Fewer features in real life counts as a gap | Tracts can score high even when fully mapped | Set a better expected value for each tract |
| Half of all tracts score 0 on each component | This follows from using the median. A whole group that is poorly mapped does not show up | Avoid a median cut-off within groups |
| The urban/rural result depends on the benchmark | Average gaps are 0.15 rural and 0.21 urban with RUCA groups, but 0.33 rural and 0.20 urban with one shared median | Do not draw an urban/rural conclusion from this score |
| The sensitivity test in section 3b is limited | All three versions compare tracts only within their own group, so they share the same weakness | Also test a benchmark that is not group-based |
| The road component is skipped for 171 tracts with no named road in Overture | The organisers skip it only when their reference has no road. If the road exists but Overture lacks it, the gap should be 1 | Decide on a rule and test its effect |
| Few components are undefined: 2% to 4% of tracts per region | The organisers report 21% to 55%, so the scores may differ a lot from the true ones | Keep in mind when comparing with any Zindi score |

## Section 4: Exploring the gap score

| Point | Why it matters | Action |
|---|---|---|
| The spike at 0 comes from the method | Any tract at or above the median counts as "no gap", so 0 does not mean fully mapped | Do not describe these tracts as fully mapped |
| The urban/rural chart has the section 3 problem | Its difference reverses with another benchmark | Do not use it as a finding |
| The region ranking is unreliable | Group medians are pooled across regions and mostly set by Texas, so Eastern Oklahoma's low average may not mean better mapping | Recheck with the improved score |
| Texas hides the other regions in the histogram | It shows counts, and Texas has 64% of the tracts | Plot percentages within each region |
| Some checks are missing | We cannot yet see whether high gaps fall in believable places | Add a map of the scores, a chart for each component and a closer look at the highest-scoring tracts |

## Section 5: Features and models

| Point | Why it matters | Action |
|---|---|---|
| The models are tested against the stand-in score | RMSE 0.116 shows how well the model predicts our own formula. It says nothing about error against the true scores | Do not present it as expected challenge performance |
| The gap score is already known for these tracts | It is calculated directly from Overture, housing and population data, so the model does not add a better estimate. It shows which tract characteristics go with a high score | Use the models to explain patterns, and decide what a submission should contain |
| Random 5-fold results are optimistic | Neighbouring tracts fall in both training and test data. In a rerun of gradient boosting, R² fell from 0.46 (random) to 0.39 (whole counties held out) and 0.24 (whole regions held out) | Lead with the county and region results |
| Results in a new region are modest | With a region held out, RMSE is 0.134, against 0.157 for predicting the average | Expect weaker results for Eastern Washington |
| Linear regression and Ridge fail in new regions | R² is below 0, which is worse than predicting the average | Do not use them for new regions |
| `svi_pop` and `usfs_PopCount_sum` are still inputs | The notebook says population was removed. The effect is small: R² without them is 0.45 (random) and 0.23 (region held out) | Remove them for consistency |
| Population density and RUCA codes are inputs | RUCA also defines the peer groups, so part of the model's result may reflect how the score was built. Without them, region-held-out R² falls to 0.12 | Mention this when interpreting feature importance |
| Model settings were not tuned | The comparison may not show each model at its best | Tune after the gap score is improved |

## Section 6: Interpreting the model

| Point | Why it matters | Action |
|---|---|---|
| Population density is the strongest feature, but probably reflects the formula | In the densest tenth of tracts the building gap averages 0.49, most likely because apartments mean few buildings per home. In the sparsest tenth it is 0.05 | Do not report density as a cause of poor mapping |
| The average hides opposite patterns | From the sparsest to the densest tenth, the building gap rises from 0.05 to 0.49 while the road gap falls from 0.32 to 0.12 | Interpret buildings, roads and POIs separately |
| "Drivers" in the chart title suggests causes | Feature importance shows what the model relies on, not what causes a gap | Use "most important features" |
| Importance is measured on the training data | The model fits training data much better (R² 0.85) than unseen counties (0.38). In one test on unseen counties, the top five features stayed the same, but `svi_minority`, `cvi_baseline_health` and `svi_housing_transport` fell to about 0.02 or less | Measure importance on held-out counties. Do not claim that social vulnerability drives the score |
| Many top features overlap with density | `usfs_Exposure_mean` has a rank correlation of -0.84 with density, and `pct_urban` 0.82, so the model can swap one for another | Interpret them as a group |
| `usfs_HURisk_mean` was kept | It is the second most important feature and is based on housing units. Similar columns (`usfs_HUExposure_mean`, `usfs_HUImpact_mean`) were removed | Treat all housing-based wildfire columns the same way |

## Section 7: Equity analysis and priority tracts

"Similar tracts" below means the same region and the same tenth of tracts by population density.

| Point | Why it matters | Action |
|---|---|---|
| The equity tables do not support the hypothesis, but do not disprove it either | The most vulnerable quarter of tracts has a slightly lower average gap than the rest (by 0.02, or 0.04 against similar tracts). All of this rests on the stand-in score | Do not conclude either way until the gap score is improved |
| Simple averages mix in density and region | Tracts with a large wildfire have a road gap 0.16 higher than others, but only 0.08 higher than similar tracts | Compare similar tracts, as in the [bias test plan](evaluation.md) |
| Hazard is barely tested | Only drought is compared with the gap. Wildfire and heat are not | Test all three hazards |
| The error columns (`mean_pred`, `MAE`) do not measure bias in the map | They show whether the model predicts the stand-in score equally well for each group | Report them separately from the gap results |
| The priority list depends on the gap score | Roads are the largest part of the gap in 32 of the 60 tracts. In 9 of the 49 tracts with a sizeable road gap (above 0.25), total road length per km² is normal for the type of tract | Rebuild the list with the improved score before recommending any tract |
| The priority weights (50% gap, 25% hazard, 25% vulnerability) are a judgement | The list is fairly stable: 49 to 54 of the 60 tracts stay when the weights change | Explain the choice and report this test |
| The list is ranked within each region | Every region gets 15 tracts, whatever its size or need | State this clearly |
| Texas border counties are a lead, not a finding | Maverick, Starr, Webb and Zapata have higher road (+0.11) and POI (+0.08) gaps than similar Texas tracts, but lower building gaps (-0.21), so the overall gap is about the same. There are only 105 tracts, 69 of them in Webb | Follow up with the improved score |

## Section 8

To be added as each section is reviewed.
