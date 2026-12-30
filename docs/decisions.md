# Key Decisions

Newest first. Add an entry for each choice that affects the results.

## 31 December 2026: add fire stations and schools to the places gap, but not EMS

**Decision:** the places gap is now the average of a facility half (fire stations and schools) and an all-places half. Fire stations are scored by distance to the nearest one, and schools by number, both against comparable tracts.

**Why:** the organisers' published method counts these facilities. In our own tests the change improves detection slightly in both versions (0.736 to 0.747, and 0.734 to 0.746). EMS is left out because our tests could not detect missing sites ([results](evaluation.md#3-adding-fire-stations-and-schools)).

**Alternatives considered:** counting fire stations (71% of tracts would get a full gap), distance for schools, and matching category names loosely as in the first notebook, which also counts preschools and dance, music and driving schools.

## 31 December 2026: keep the 50 similar tracts as the main version (proposed)

**Proposal:** build the next improvements on the 50 similar tracts, and keep RUCA + density + household size as a cross-check and a simpler explanation for the report. To be confirmed by the team.

**Why:** the two perform almost the same in our own tests. The similar tracts are slightly better at finding missing buildings (0.80 against 0.79), and every tract always has 50 others to compare with, so another characteristic can be added without making groups too small. This does not rely on any Zindi score.

## 31 December 2026: add household size to the RUCA + density groups, but not land area

**Decision:** split the groups by household size as well as RUCA type and density.

**Why:** household size improves finding missing buildings from 0.76 to 0.79. Land area adds almost nothing, because it nearly mirrors density (rank correlation -0.93), and further splits make groups too small ([results](evaluation.md#which-characteristics-matter)).

## 31 December 2026: do not tune to the Zindi scores

**Decision:** do not submit flat files (the same score for every tract) to work out the average of the hidden scores, and do not use any Zindi score to set or adjust the gap score.

**Why:** this would leak information from the test data into the method. The result would look better without the gap measurement being better, and the Zindi score would no longer be a fair test.

**Instead:** base changes on the organisers' published method, the provided data and our own tests. Finish a version first, then submit it as a check.

## 31 December 2026: compare each tract with its 50 most similar tracts

**Decision:** try a gap score that compares each tract with the 50 tracts closest to it in population density, land area and household size (people per housing unit). Try RUCA + density groups afterwards.

**Why:**

- RUCA groups are too broad. Code 1 alone covers 72% of tracts, and code 10 mixes nearly empty areas with fairly settled ones.
- In our tests, similar tracts gave far smaller false road gaps in sparsely populated areas and found missing buildings more reliably. Results are in [evaluation.md](evaluation.md#2-how-to-group-tracts).

**Rules for choosing grouping characteristics:**

- **Use** what affects how many buildings, roads and places really exist: density, land area, household size, and urban or rural type.
- **Do not use Overture's own counts.** The gap score is meant to test them.
- **Do not use minority share, social vulnerability, tribal status or climate hazards.** If poorly mapped communities are compared only with each other, they look normal and the bias disappears.

**Alternatives considered:** RUCA alone (first notebook), county urban/rural class, density groups, RUCA + density, population size, social vulnerability, minority share.

**Still unsolved:** Overture is still compared with Overture, so a whole set of similar tracts that is poorly mapped would not show up.

## 31 December 2026: update the two new notebooks in place

**Decision:** leave `AMLAI_coverage_gap_v3.ipynb` as it is. Make further changes in the two new notebooks and overwrite their submission files, with no new files for each change.

**Why:** the first version stays available as the baseline, and there is one current file per version. Earlier versions remain in the git history, so each Zindi score is recorded with the commit that holds its file.
