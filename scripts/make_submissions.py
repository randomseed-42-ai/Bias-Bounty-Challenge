"""Write one Zindi submission file per model from AMLAI_coverage_gap_v3.ipynb.

The target, features and model settings are the notebook's (sections 3 and 5). Eastern
Washington is added so that all 9,794 scored tracts are covered. Every prediction comes from
a model that did not see that tract in training (5-fold, seed 42).

Usage: python scripts/make_submissions.py [--models Ridge Lasso ...] [--jobs 6]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from pyarrow.fs import S3FileSystem
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LassoCV, LinearRegression, RidgeCV
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.tree import DecisionTreeRegressor

SEED = 42
REPO = Path(__file__).resolve().parent.parent
ROOT = "us-west-2.opendata.source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge"
REGIONS = ["northern-ca", "eastern-ok", "maricopa-az", "south-central-tx", "eastern-wa"]
# target name -> (submission value column, submission flag column)
TARGETS = {
    "score": ("coverage_gap_score", None),
    "road": ("transport_gap", "transport_defined"),
    "bldg": ("building_gap", "building_defined"),
    "poi": ("poi_gap", "poi_defined"),
}
SUBTYPES = ["fire", "ems", "schools", "cbp"]


def signed_log(a):
    return np.sign(a) * np.log1p(np.abs(a))


def clip4(a):
    return np.clip(a, -4, 4)


def linear(est):
    return make_pipeline(SimpleImputer(strategy="median"), FunctionTransformer(signed_log),
                         StandardScaler(), FunctionTransformer(clip4), est)


def build_model(name):
    impute = SimpleImputer(strategy="median")
    return {
        "Linear": lambda: linear(LinearRegression()),
        "Ridge": lambda: linear(RidgeCV(alphas=np.logspace(-3, 3, 25))),
        "Lasso": lambda: linear(LassoCV(cv=5, random_state=SEED, max_iter=20000)),
        "DecisionTree": lambda: make_pipeline(impute, DecisionTreeRegressor(
            max_depth=5, min_samples_leaf=20, random_state=SEED)),
        "RandomForest": lambda: make_pipeline(impute, RandomForestRegressor(
            n_estimators=400, min_samples_leaf=5, n_jobs=1, random_state=SEED)),
        "GradBoost": lambda: HistGradientBoostingRegressor(
            max_iter=400, learning_rate=0.05, random_state=SEED),
    }[name]()


MODELS = ["Linear", "Ridge", "Lasso", "DecisionTree", "RandomForest", "GradBoost"]


def load_data(sample):
    fs = S3FileSystem(anonymous=True, region="us-west-2")
    strata = pd.concat([pd.read_parquet(
        f"{ROOT}/strata/{r}/{r}-strata-tract-table.parquet", filesystem=fs) for r in REGIONS])
    acs = pd.concat([pd.read_parquet(
        f"{ROOT}/reference/{r}/{r}-census-acs-housing.parquet", filesystem=fs,
        columns=["GEOID", "housing_units"]) for r in REGIONS])
    overture = pd.concat([pd.read_csv(p, dtype={"GEOID": str}) for p in (
        REPO / "amlai_outputs/overture_tract_features.csv",
        REPO / "outputs/overture_features_eastern-wa.csv")])
    df = sample[["GEOID", "region"]]
    for part in (strata, acs, overture):
        df = df.merge(part.drop(columns="region", errors="ignore"), on="GEOID", how="left",
                      validate="one_to_one")
    assert df["ov_buildings"].notna().all() and df["pop_total"].notna().all()
    return df


def derived_gaps(df):
    """Notebook section 3: shortfall against the median of tracts with the same RUCA code."""
    rates = pd.DataFrame({
        "bldg": np.where(df.housing_units > 0, df.ov_buildings / df.housing_units, np.nan),
        "road": np.where(df.area_km2 > 0, df.ov_named_road_km / df.area_km2, np.nan),
        "poi": np.where(df.pop_total > 0, 1000 * df.ov_pois / df.pop_total, np.nan)})
    peer = df.ruca_primary.round().fillna(-1)
    gaps = (1 - rates / rates.groupby(peer).transform("median")).clip(0, 1)
    gaps.loc[df.ov_named_road_km == 0, "road"] = np.nan
    gaps["score"] = gaps[["bldg", "road", "poi"]].mean(axis=1)
    return gaps


def fit_predict(name, X, y, train, test):
    train = train[~np.isnan(y[train])]
    return np.clip(build_model(name).fit(X.iloc[train], y[train]).predict(X.iloc[test]), 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", choices=MODELS, default=MODELS)
    ap.add_argument("--jobs", type=int, default=6)
    args = ap.parse_args()

    sample = pd.read_csv(REPO / "SampleSubmission.csv", dtype={"GEOID": str})
    df = load_data(sample)
    gaps = derived_gaps(df)
    features = pd.read_csv(REPO / "amlai_outputs/features_used.csv").iloc[:, 0].tolist()
    X = df[features].astype(float)
    kfold = list(KFold(5, shuffle=True, random_state=SEED).split(X))
    by_region = [(np.where(df.region != r)[0], np.where(df.region == r)[0]) for r in REGIONS]

    jobs = [(m, t, "5-fold", i, tr, te) for m in args.models for t in TARGETS
            for i, (tr, te) in enumerate(kfold)]
    jobs += [(m, "score", "leave-region-out", i, tr, te) for m in args.models
             for i, (tr, te) in enumerate(by_region)]
    preds = Parallel(n_jobs=args.jobs)(
        delayed(fit_predict)(m, X, gaps[t].values, tr, te) for m, t, _, _, tr, te in jobs)

    rows = []
    for m in args.models:
        out = sample.copy()
        for t, (value, flag) in TARGETS.items():
            for (jm, jt, scheme, _, _, te), p in zip(jobs, preds):
                if (jm, jt, scheme) == (m, t, "5-fold"):
                    out.loc[te, value] = p
            if flag:
                out[flag] = gaps[t].notna().values
                out.loc[~out[flag], value] = 0.0
        # The notebook has no gap for the separate facility types, so mark them "not defined".
        for s in SUBTYPES:
            out[f"poi_gap_{s}"], out[f"poi_defined_{s}"] = 0.0, False
        out.to_csv(REPO / f"submissions/submission_{m}.csv", index=False)

        for scheme in ("5-fold", "leave-region-out"):
            y, folds = gaps["score"].values, []
            for (jm, jt, js, _, _, te), p in zip(jobs, preds):
                if (jm, jt, js) == (m, "score", scheme):
                    ok = ~np.isnan(y[te])
                    folds.append((mean_squared_error(y[te][ok], p[ok]) ** 0.5,
                                  r2_score(y[te][ok], p[ok])))
            rmse, r2 = np.mean(folds, axis=0)
            rows.append({"model": m, "cv": scheme, "RMSE": round(rmse, 4), "R2": round(r2, 4)})

    path = REPO / "submissions/model_scores.csv"
    scores = pd.DataFrame(rows)
    if path.exists():
        old = pd.read_csv(path)
        scores = pd.concat([old[~old.model.isin(args.models)], scores])
    scores["order"] = scores.model.map(MODELS.index)
    scores.sort_values(["order", "cv"]).drop(columns="order").to_csv(path, index=False)
    print("tracts with a derived gap:", int(gaps.score.notna().sum()), "of", len(df),
          "| naive RMSE:", round(gaps.score.std(ddof=0), 4))
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
