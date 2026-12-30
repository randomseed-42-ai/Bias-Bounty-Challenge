# Bias Bounty Mapping Equity Challenge

Predict a coverage gap score (0 = fully mapped, 1 = not mapped) for each U.S. Census tract in Overture Maps, scored by RMSE. Read [docs/challenge-overview.md](docs/challenge-overview.md) for the objective, evaluation criteria and rules.

## Python environment

- Use the base conda environment for all development and library installs. Do not create a virtual or conda environment.
- On this machine, base is `/Users/shyamkasi/tmp/yes/bin/python`. Plain `python3` can resolve to Homebrew's Python instead, so call base by its full path in scripts and shell commands.
- Install libraries with `/Users/shyamkasi/tmp/yes/bin/python -m pip install <package>`.
- The tutorial notebook describes a `uv`/`juv` setup. Ignore it and use base.

## Reading the data

Use [bias_bounty_explore_tutorial.ipynb](bias_bounty_explore_tutorial.ipynb) as the reference for reading challenge data, including strata. Its setup cell defines `s3_path(region, layer, prefix)` and an anonymous S3 filesystem; pass `prefix="strata"` for strata tables. The same pattern without the notebook's extra libraries:

```python
import pandas as pd
from pyarrow.fs import S3FileSystem

ROOT = "us-west-2.opendata.source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge"
ANON = S3FileSystem(anonymous=True, region="us-west-2")

region = "maricopa-az"
strata = pd.read_parquet(
    f"{ROOT}/strata/{region}/{region}-strata-tract-table.parquet", filesystem=ANON
)
```

- Regions: `maricopa-az`, `northern-ca`, `eastern-ok`, `south-central-tx`, `eastern-wa`. The notebook's `REGIONS` list leaves out `eastern-wa`; include it.
- `SampleSubmission.csv` is the list of tracts to score (9,794). Its scores are placeholders, not labels. Filter strata to these tracts, because the `south-central-tx` table has 7 extra.
- Read `GEOID` as text (`dtype={"GEOID": str}` for CSVs). Reading it as a number drops leading zeros and breaks joins.

## Challenge rules that affect code

- Do not use TIGER/Line roads, Microsoft building footprints, HIFLD/USGS facilities or County Business Patterns from any source to rebuild or approximate the target. They were removed from the challenge data on purpose.
- Use only the provided datasets for the scored submission. Extra public data is allowed for the Best Bias Discovery prize only.
- Use Overture release `2026-08-19.0` only, from the supplied files.
- No AutoML or paid services. Set random seeds so results can be reproduced.

## Notebooks and submission files

- Do not edit `AMLAI_coverage_gap_v3.ipynb`; it is the baseline.
- Two versions are being developed. Make further changes in their existing notebooks and overwrite their existing submission files. Do not create new notebooks or submission files for each change.

  | Version | Notebook | Submission files |
  |---|---|---|
  | 50 similar tracts | `coverage_gap_similar_tracts.ipynb` | `submission_similar50_gap.csv`, `submission_similar50_GradBoost.csv` |
  | RUCA + density + household size | `coverage_gap_ruca_density.ipynb` | `submission_ruca_density_gap.csv`, `submission_ruca_density_GradBoost.csv` |

- Reuse the shared code: loading and model settings in `scripts/make_submissions.py`, and rates, gaps, tests and output files in `scripts/gap_tools.py`.
- Because files are overwritten, record the commit that holds each submitted file next to its score in `docs/evaluation.md`.
- Never use Zindi scores to set or adjust the gap score.

## Documentation

Keep documentation in `docs/`, one file per topic. Create a file when there is first something to record, and update it in the same piece of work as the change it describes.

| File | Contents |
|---|---|
| `docs/challenge-overview.md` | Challenge, objective, evaluation criteria and rules |
| `docs/milestones.md` | Milestones reached, with dates and results |
| `docs/decisions.md` | Key decisions: date, what was decided, why, and alternatives considered |
| `docs/roadmap.md` | Roadmap and to-do list |
| `docs/notebook-review.md` | Review of the first notebook: points to watch for and actions, by section |
| `docs/data.md` | Central reference for dataset definitions: sources, columns, dates covered, quality issues |
| `docs/features.md` | Feature definitions, source columns and reasoning |
| `docs/models.md` | Models tried, settings, assumptions and results |
| `docs/evaluation.md` | Validation approach, metrics, leaderboard scores and bias analysis |

Define each dataset and column in `docs/data.md` only, and link to it from the other documents.
