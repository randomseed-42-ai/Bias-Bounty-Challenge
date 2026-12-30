# Models

Last updated: 31 December 2026

## Submission files

[scripts/make_submissions.py](../scripts/make_submissions.py) trains the six models from `AMLAI_coverage_gap_v3.ipynb` and writes one file each to `submissions/`. Each file has the same 9,794 tracts, row order and 17 columns as `SampleSubmission.csv`.

| Model | File | RMSE, 5-fold | R², 5-fold | RMSE, region left out | R², region left out |
|---|---|---:|---:|---:|---:|
| Gradient boosting | `submission_GradBoost.csv` | 0.117 | 0.45 | 0.131 | 0.29 |
| Random forest | `submission_RandomForest.csv` | 0.121 | 0.40 | 0.134 | 0.25 |
| Ridge | `submission_Ridge.csv` | 0.137 | 0.24 | 0.158 | -0.06 |
| Linear | `submission_Linear.csv` | 0.137 | 0.24 | 0.163 | -0.14 |
| Decision tree | `submission_DecisionTree.csv` | 0.137 | 0.24 | 0.146 | 0.11 |
| Lasso | `submission_Lasso.csv` | 0.138 | 0.23 | 0.150 | 0.06 |

Predicting the average for every tract gives an RMSE of 0.157. Exact figures are in `submissions/model_scores.csv`.

**These scores do not estimate the Zindi score** (gradient boosting scored 0.198 on the public leaderboard; see [evaluation.md](evaluation.md#4-leaderboard-scores)). They measure how well each model predicts the notebook's own gap score, because the organisers' true scores were not released. The known problems with that gap score are in [roadmap.md](roadmap.md).

## How the predictions are made

- **Target:** the notebook's gap score. Each tract's buildings per housing unit, named-road km per km² and places per 1,000 residents are compared with the median of tracts that share its RUCA code.
- **Features:** the notebook's 124 strata columns, listed in `amlai_outputs/features_used.csv` and defined in [data.md](data.md).
- **Settings:** the same as the notebook, with seed 42.
- **Each tract is predicted by a model that did not train on it.** The tracts are split into five groups, and each group is predicted by a model trained on the other four. Otherwise the tree models would largely repeat the gap score they had already seen.
- **Range:** predictions are limited to 0 to 1.

## Differences from the notebook

- **Eastern Washington is included**, in training as well as prediction. This also changes the group medians slightly, so scores differ a little from `amlai_outputs/model_results.csv`.
- **Component columns are filled in.** `transport_gap`, `building_gap` and `poi_gap` come from the same type of model, trained on each component separately. `coverage_gap_score` is predicted directly, as in the notebook, so it is close to the average of the three but not equal to it.

## Limits

- **The `_defined` flags follow our gap score, not the organisers'.** They are `False` where our component could not be calculated: 179 tracts for roads, 82 for buildings and 27 for places.
- **Fire, EMS, school and business (`cbp`) gaps are not estimated in the six files above.** The notebook has no gap for them, so they are 0 with the flag `False`. The newer versions fill in fire, schools and all places (`cbp`), but not EMS.
- **Seven tracts have no gap score to train on**, but every model still predicts a score for them.
- **Lasso did not fully converge** on some folds with the notebook's settings. The notebook hides this warning.

## Versions with new gap scores

Each notebook trains the same gradient boosting model, with the same 124 features, on its own gap score. It writes two files: `_gap` is the gap score itself (the 7 tracts with no score get the model's prediction), and `_GradBoost` is the model's predictions.

| Version | Notebook | Files |
|---|---|---|
| 50 similar tracts | [coverage_gap_similar_tracts.ipynb](../coverage_gap_similar_tracts.ipynb) | `submission_similar50_gap.csv`, `submission_similar50_GradBoost.csv` |
| RUCA + density + household size | [coverage_gap_ruca_density.ipynb](../coverage_gap_ruca_density.ipynb) | `submission_ruca_density_gap.csv`, `submission_ruca_density_GradBoost.csv` |

| Test | RUCA: RMSE / R² | RUCA + density + household: RMSE / R² | 50 similar: RMSE / R² |
|---|---:|---:|---:|
| Random 5-fold | 0.117 / 0.45 | 0.116 / 0.32 | 0.115 / 0.33 |
| Unseen counties | 0.123 / 0.38 | 0.122 / 0.24 | 0.122 / 0.25 |
| Unseen region | 0.131 / 0.29 | 0.130 / 0.13 | 0.131 / 0.14 |
| Predicting the average | 0.157 | 0.140 | 0.141 |

Both new versions now include fire stations and schools in the places gap. The model can hardly predict those two parts (R² of 0.07 to 0.14), so they are carried mainly by the `_gap` files.

**The better the comparison groups, the less the model can predict.** A likely reason is that part of what it learned at first was the link between low density and false road gaps, which the new versions reduce. A lower R² here does not mean a worse gap score.

## Reproduce

```bash
PY=/Users/shyamkasi/tmp/yes/bin/python
$PY scripts/overture_features.py eastern-wa outputs/overture_features_eastern-wa.csv
$PY scripts/make_submissions.py
```

The first command counts Eastern Washington's Overture features; the other four regions use the notebook's saved counts. The random forest is by far the slowest model, at about 7 minutes. Use `--models` to run only some of them. The other versions are produced by running their notebooks, which take a minute or two each. If the facility files in `outputs/` are missing, run `scripts/facility_features.py` first. Steps shared by the notebooks are in [scripts/gap_tools.py](../scripts/gap_tools.py).
