# Roadmap and To-Do List

Last updated: 29 December 2026

## Main problem: improve the gap measurement

**Status:** open. To be worked on after the notebook review.

The true coverage gap scores were not released, so `AMLAI_coverage_gap_v3.ipynb` uses a stand-in. It compares each tract's buildings, named roads and places with the median of tracts that share its RUCA code, and treats anything below the median as a gap.

**The problem:** this cannot tell features missing from the map apart from features that do not exist in real life. A fully mapped tract with few major roads still gets a high road gap. Everything after section 3 of the notebook (models, equity findings, priority tracts) depends on this score.

**Evidence, from the notebook's saved features (four regions):**

- Among rural tracts (RUCA 10), the least populated quarter has an average road gap of 0.45, against 0.03 for the most populated quarter.
- Of the 4,461 tracts with a road gap, 31% have at least as much total road per km² as the median of similar tracts.
- Half of all tracts score 0 on each component, because the benchmark is a median. A whole group that is poorly mapped would not show up.
- The urban/rural result depends on the benchmark. Average gaps are 0.15 rural and 0.21 urban with RUCA groups, but 0.33 rural and 0.20 urban with one shared median.
- At least one component is undefined in 2% to 4% of tracts per region, against 21% to 55% in the organisers' scores.

**Ideas to test:**

- [ ] Estimate each tract's expected buildings, roads and places from several factors together, such as population density, land area and housing units, instead of one group median.
- [ ] Look for contradictions within a tract, such as many homes but few buildings, or many buildings but few streets.
- [ ] Add fire station, EMS and school coverage to the POI component, using the exact categories listed in the dataset README.
- [ ] Decide how to score the 171 tracts with no named road in Overture.
- [ ] Compare 20 to 30 high-gap tracts with satellite images. Use this only to judge the method, not to create scores.
- [ ] Keep the current score as the baseline for comparison.

**Constraint:** use only the provided datasets. The removed reference layers must not be used from any source.

## To do

- [ ] Finish reviewing `AMLAI_coverage_gap_v3.ipynb` (sections 1 to 7 done, 8 remaining); points to watch for are in [notebook-review.md](notebook-review.md)
- [ ] Add Eastern Washington (415 tracts) to the features, the gap score and `docs/data.md`
- [ ] Decide whether to remove the remaining population features, `svi_pop` and `usfs_PopCount_sum`, from the model inputs (tested: little effect on accuracy)
- [ ] Run the bias test plan in [evaluation.md](evaluation.md) once the gap score is improved
- [ ] Follow up the Texas border counties as a possible entry for Best Bias Discovery
- [ ] Rebuild the priority tract list once the gap score is improved
- [ ] Check whether Zindi still accepts and scores submissions
- [ ] Create a submission file covering all 9,794 tracts
- [ ] Adapt the notebook to run in the base Python environment instead of Google Colab
