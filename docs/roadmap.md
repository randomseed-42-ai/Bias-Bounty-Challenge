# Roadmap and To-Do List

Last updated: 31 December 2026

## Main problem: improve the gap measurement

**Status:** open. Comparing each tract with its 50 most similar tracts improved the public score from 0.198 to 0.171; see [evaluation.md](evaluation.md#3-leaderboard-scores).

The true coverage gap scores were not released, so `AMLAI_coverage_gap_v3.ipynb` uses a stand-in. It compares each tract's buildings, named roads and places with the median of tracts that share its RUCA code, and treats anything below the median as a gap.

**The problem:** this cannot tell features missing from the map apart from features that do not exist in real life. A fully mapped tract with few major roads still gets a high road gap. Everything after section 3 of the notebook (models, equity findings, priority tracts) depends on this score.

**Evidence, from the notebook's saved features (four regions):**

- Among rural tracts (RUCA 10), the least populated quarter has an average road gap of 0.45, against 0.03 for the most populated quarter.
- Of the 4,461 tracts with a road gap, 31% have at least as much total road per km² as the median of similar tracts.
- Half of all tracts score 0 on each component, because the benchmark is a median. A whole group that is poorly mapped would not show up.
- The urban/rural result depends on the benchmark. Average gaps are 0.15 rural and 0.21 urban with RUCA groups, but 0.33 rural and 0.20 urban with one shared median.
- At least one component is undefined in 2% to 4% of tracts per region, against 21% to 55% in the organisers' scores.

**Why this comes first:** the models learn from this score, so a better model would only copy its errors more accurately. Features come second and model choice third.

## Improvement plan

Proposed on 29 December 2026. First step built on 31 December 2026: a gap score based on the 50 most similar tracts.

### 1. Gap calculation

- [x] **Compare each tract with its 50 most similar tracts** instead of its RUCA group ([decision](decisions.md), [results](evaluation.md#2-how-to-group-tracts))
- [x] **Submit `submission_similar50_GradBoost.csv`** (public 0.1710)
- [ ] **Submit `submission_similar50_gap.csv`** to see whether the model adds anything
- [x] **Try RUCA + density groups,** with household size added ([results](evaluation.md#the-gap-versions-on-all-9794-tracts))
- [ ] **Submit `submission_ruca_density_GradBoost.csv`** as a check on the finished version
- [ ] **Estimate what each tract should have.** Predict expected buildings, roads and places from population density, land area and housing units together, instead of one group median.
- [ ] **Rework the road gap.** Start here, because its problems are the best evidenced (see above). Decide how to score the 171 tracts (four regions) with no named road in Overture. The organisers leave the road gap out of the average for tracts with no reference highway, while we calculate one for nearly every tract.
- [ ] **Add fire stations, EMS and schools to the POI gap,** using the exact categories in the dataset README. The README says fire stations drive the facility half of the organisers' POI component.
- [ ] **Look for contradictions within a tract,** such as many homes but few buildings, or many buildings but few streets.
- [ ] **Review the benchmark.** The organisers set the gap to 0 wherever Overture matches or exceeds the reference. Ours compares with a median, so about half of tracts get a gap on each part even if nothing is missing. Choose a better benchmark from the published method and our own tests, not from Zindi scores.

### 2. Features

- [ ] **Use each tract's own Overture data in the final score.** The model sees only strata columns, which explain about 45% of the variation in our gap score. Compare three options: the gap score itself, the model's prediction, and a blend.
- [ ] **Test removing weak features.** `svi_minority`, `cvi_baseline_health` and `svi_housing_transport` add almost nothing in counties the model has not seen.
- [ ] **Decide on the risky features.** `usfs_HURisk_mean` is the second most important feature but is based on housing data. `svi_pop` and `usfs_PopCount_sum` are population counts; removing them had little effect on accuracy.
- [ ] **Do not treat feature importance as evidence of bias yet.** Density ranks high partly because of how the gap score is calculated.

### 3. Model selection

- **Keep gradient boosting for now.** It has the lowest error of the six models. Random forest ranks tracts almost the same way (0.93 rank correlation), so combining the two should add little.
- [ ] **Choose models by their error on unseen counties and regions.** Random splits look slightly too good. In the four-region test, gradient boosting's RMSE was 0.116 with random splits, 0.123 by county and 0.133 by region.
- [ ] **Leave tuning until the gap score is improved.**

### 4. How we check progress

- [ ] **Test each new gap score ourselves.** Remove some Overture features on purpose, such as 30% of a tract's buildings, and see whether the gap score detects it. Also check that sparsely populated tracts are not given false gaps.
- [ ] **Compare 20 to 30 high-gap tracts with satellite images.** Use this only to judge the method, not to create scores.
- [ ] **Use Zindi only to check a finished version,** never to set or adjust the gap score ([decision](decisions.md)).
- [ ] **Keep the current gap score as the baseline** for comparison.

**Constraint:** use only the provided datasets. The removed reference layers must not be used from any source.

## To do

- [ ] Finish reviewing `AMLAI_coverage_gap_v3.ipynb` (sections 1 to 7 done, 8 remaining); points to watch for are in [notebook-review.md](notebook-review.md)
- [x] Add Eastern Washington (415 tracts) to the features and the gap score (`scripts/make_submissions.py`)
- [ ] Profile Eastern Washington's columns in `docs/data.md`
- [ ] Run the bias test plan in [evaluation.md](evaluation.md) once the gap score is improved
- [ ] Follow up the Texas border counties as a possible entry for Best Bias Discovery
- [ ] Rebuild the priority tract list once the gap score is improved
- [x] Check whether Zindi still accepts and scores submissions (yes: public score received, 29 December 2026)
- [x] Create submission files covering all 9,794 tracts, one per notebook model; see [models.md](models.md)
- [ ] Choose which two submissions to put forward for private scoring
- [ ] Adapt the notebook to run in the base Python environment instead of Google Colab
