"""Shared steps for the gap score notebooks: rates, gaps, our own tests, model and output files.

A "method" is a function that takes the rates table and returns the gaps table.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score, roc_auc_score
from sklearn.model_selection import GroupKFold, KFold
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

import make_submissions as ms

SEED = 42
PARTS = ["bldg", "road", "poi"]


def rates(d):
    """Buildings per housing unit, named-road km per km2, places per 1,000 residents."""
    return pd.DataFrame({
        "bldg": np.where(d.housing_units > 0, d.ov_buildings / d.housing_units, np.nan),
        "road": np.where(d.area_km2 > 0, d.ov_named_road_km / d.area_km2, np.nan),
        "poi": np.where(d.pop_total > 0, 1000 * d.ov_pois / d.pop_total, np.nan)}, index=d.index)


def gap_from_expected(r, expected):
    """gap = 1 - rate / expected, kept between 0 and 1. The score averages the defined parts."""
    gaps = pd.DataFrame(index=r.index)
    for part in PARTS:
        # If comparable tracts typically have none, nothing is expected, so the gap is 0.
        ratio = np.where(expected[part] > 0, r[part] / expected[part].where(expected[part] > 0), 1)
        gaps[part] = np.where(r[part].notna(), np.clip(1 - ratio, 0, 1), np.nan)
    gaps.loc[r.road == 0, "road"] = np.nan
    gaps["score"] = gaps[PARTS].mean(axis=1)
    return gaps


def group_method(groups):
    """Compare each tract with the median of its group."""
    return lambda r: gap_from_expected(r, r.groupby(groups).transform("median"))


def similar_method(d, k=50):
    """Compare each tract with the k most similar tracts by density, area and household size."""
    household = (d.pop_total / d.housing_units.where(d.housing_units > 0)).where(d.pop_total > 0)
    Z = StandardScaler().fit_transform(pd.DataFrame({
        "density": np.log(d.pop_total / d.area_km2 + 0.1), "area": np.log(d.area_km2),
        "household": np.log(household.fillna(household.median()))}))
    base, near = rates(d), {}
    for part in PARTS:
        pool = np.where(base[part].notna())[0]
        found = pool[NearestNeighbors(n_neighbors=k + 1).fit(Z[pool]).kneighbors(Z)[1]]
        itself = found == np.arange(len(d))[:, None]
        itself[~itself.any(axis=1), -1] = True  # tract not in its own list: drop the furthest
        near[part] = found[~itself].reshape(len(d), k)
    return lambda r: gap_from_expected(r, pd.DataFrame(
        {p: np.median(r[p].values[near[p]], axis=1) for p in PARTS}, index=r.index))


def run_tests(methods, d, share=0.3, repeats=10):
    """Our own tests, one row per method. See docs/evaluation.md, section 2."""
    r = rates(d)
    rng = np.random.default_rng(SEED)
    draws = [rng.random(len(d)) < 0.2 for _ in range(repeats)]
    minority = d.svi_minority.fillna(d.svi_minority.median()).rank(method="first")
    high = (pd.qcut(minority, 4, labels=False) == 3).values
    rural = d.ruca_primary == 10
    quarter = pd.qcut((d.pop_total / d.area_km2)[rural].rank(method="first"), 4, labels=False)

    def remove(mask):
        out = r.copy()
        out.loc[mask] *= 1 - share
        return out

    def difference(s):
        return s[high].mean() - s[~high].mean()

    rows = {}
    for name, method in methods.items():
        base, row = method(r), {}
        hidden = [method(remove(mask)) for mask in draws]
        for part, label in zip(PARTS + ["score"], ["buildings", "roads", "places", "overall"]):
            row[f"find: {label}"] = np.mean([
                roc_auc_score(m[g[part].notna()], g[part].dropna()) for m, g in zip(draws, hidden)])
        road = base.road[rural].groupby(quarter).mean()
        row["rural road gap: sparsest"], row["rural road gap: densest"] = road[0], road[3]
        row["added minority gap seen"] = difference(method(remove(high)).score) - difference(base.score)
        rows[name] = row
    return pd.DataFrame(rows).T


def splits(d):
    X = np.zeros(len(d))
    return {
        "random 5-fold": list(KFold(5, shuffle=True, random_state=SEED).split(X)),
        "unseen counties": list(GroupKFold(5).split(X, groups=d.GEOID.str[:5])),
        "unseen region": [(np.where(d.region != r)[0], np.where(d.region == r)[0]) for r in ms.REGIONS]}


def cross_predict(d, y, folds, model="GradBoost"):
    """Predict each tract with a model that did not train on it. Returns predictions, RMSE, R2."""
    features = pd.read_csv(ms.REPO / "amlai_outputs/features_used.csv").iloc[:, 0].tolist()
    X, y = d[features].astype(float), np.asarray(y, dtype=float)
    pred, scores = np.full(len(y), np.nan), []
    for train, test in folds:
        pred[test] = ms.fit_predict(model, X, y, train, test)
        ok = test[~np.isnan(y[test])]
        scores.append((mean_squared_error(y[ok], pred[ok]) ** 0.5, r2_score(y[ok], pred[ok])))
    return pred, *np.mean(scores, axis=0)


def write_submission(name, sample, score, parts, defined):
    """Write submissions/<name>.csv in the sample format and check it."""
    out = sample.copy()
    out["coverage_gap_score"] = np.asarray(score)
    for part in PARTS:
        value, flag = ms.TARGETS[part]
        out[flag] = defined[part].values
        out[value] = np.where(out[flag], parts[part], 0.0)
    for s in ms.SUBTYPES:  # no separate gap for these yet
        out[f"poi_gap_{s}"], out[f"poi_defined_{s}"] = 0.0, False
    values = [c for c in out if "_gap" in c]
    assert list(out.columns) == list(sample.columns) and out.GEOID.equals(sample.GEOID)
    assert out.notna().all().all() and out[values].stack().between(0, 1).all()
    out.to_csv(ms.REPO / f"submissions/{name}.csv", index=False)
    print(f"{name}: {len(out)} tracts, mean {out.coverage_gap_score.mean():.3f}, max {out.coverage_gap_score.max():.3f}")
