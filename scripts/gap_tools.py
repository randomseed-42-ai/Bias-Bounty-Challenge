"""Shared steps for the gap score notebooks: rates, gaps, our own tests, model and output files.

A "method" is a function that takes the rates table and returns the gaps table.
"""
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.spatial import cKDTree
from sklearn.metrics import mean_squared_error, r2_score, roc_auc_score
from sklearn.model_selection import GroupKFold, KFold
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

import make_submissions as ms

SEED = 42
PARTS = ["bldg", "road", "poi"]
MIN_KM = 0.5  # closer than this counts as "next door"


class Facilities:
    """Overture fire stations and schools near each tract, from scripts/facility_features.py."""

    def __init__(self, d):
        self.points = pd.read_csv(ms.REPO / "outputs/facility_points.csv", dtype={"GEOID": str})
        self.tracts = d[["GEOID"]].merge(pd.read_csv(
            ms.REPO / "outputs/tract_points.csv", dtype={"GEOID": str}), on="GEOID", how="left")
        assert self.tracts.x.notna().all()
        self.own = self.points.GEOID.map(pd.Series(np.arange(len(d)), index=d.GEOID))

    def measure(self, keep=None):
        """Number of fire stations and schools in each tract, and km to the nearest fire station."""
        points = self.points if keep is None else self.points[keep]
        n = lambda kind: self.own[points.index[points.type == kind]].value_counts().reindex(
            range(len(self.tracts))).fillna(0).values
        km = np.empty(len(self.tracts))
        for region in self.tracts.region.unique():
            here = (self.tracts.region == region).values
            stations = points[(points.type == "fire") & (points.region == region)][["x", "y"]].values
            km[here] = cKDTree(stations).query(self.tracts.loc[here, ["x", "y"]].values)[0]
        return {"fire": n("fire"), "fire_km": np.maximum(km, MIN_KM), "schools": n("schools")}


def rates(d, facilities=None):
    """Buildings per housing unit, named-road km per km2, places per 1,000 residents.

    With facilities, also the fire station and school measures used in the places gap.
    """
    r = pd.DataFrame({
        "bldg": np.where(d.housing_units > 0, d.ov_buildings / d.housing_units, np.nan),
        "road": np.where(d.area_km2 > 0, d.ov_named_road_km / d.area_km2, np.nan),
        "poi": np.where(d.pop_total > 0, 1000 * d.ov_pois / d.pop_total, np.nan)}, index=d.index)
    return r if facilities is None else r.assign(**facilities.measure())


def gap_from_expected(r, expected):
    """gap = 1 - rate / expected, kept between 0 and 1. The score averages the defined parts."""
    gaps = pd.DataFrame(index=r.index)
    for part in PARTS:
        # If comparable tracts typically have none, nothing is expected, so the gap is 0.
        ratio = np.where(expected[part] > 0, r[part] / expected[part].where(expected[part] > 0), 1)
        gaps[part] = np.where(r[part].notna(), np.clip(1 - ratio, 0, 1), np.nan)
    gaps.loc[r.road == 0, "road"] = np.nan
    if "fire_km" in r:
        gaps = add_facilities(gaps, r, expected)
    gaps["score"] = gaps[PARTS].mean(axis=1)
    return gaps


def add_facilities(gaps, r, expected):
    """Places gap = mean of a facility half (fire, schools) and an all-places half.

    Fire: 0 if the tract has a station. Otherwise 1 - usual distance / its distance, where "usual"
    is the median of comparable tracts. Not defined if a station is no further away than usual.
    Schools: 1 - count / median count of comparable tracts. Not defined if that median is 0.
    EMS is left out: our tests could not tell a missing site from an area without one.
    """
    gaps = gaps.rename(columns={"poi": "places"})
    far = 1 - expected.fire_km / r.fire_km
    gaps["fire"] = np.where(r.fire > 0, 0, far.where(far > 0))
    usual = expected.schools.where(expected.schools > 0)
    gaps["schools"] = (1 - r.schools / usual).clip(0, 1)
    gaps.loc[gaps.places.isna(), ["fire", "schools"]] = np.nan  # no residents
    half = gaps[["fire", "schools"]].mean(axis=1)
    gaps["poi"] = pd.concat([half, gaps.places], axis=1).mean(axis=1)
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
        {c: np.median(r[c].values[near[c if c in PARTS else "poi"]], axis=1) for c in r}, index=r.index))


def without_facilities(method):
    return lambda r: method(r[PARTS])


def run_tests(methods, d, facilities=None, share=0.3, repeats=10):
    """Our own tests, one row per method. See docs/evaluation.md, section 2."""
    r = rates(d, facilities)
    rng = np.random.default_rng(SEED)
    draws = [rng.random(len(d)) < 0.2 for _ in range(repeats)]
    minority = d.svi_minority.fillna(d.svi_minority.median()).rank(method="first")
    high = (pd.qcut(minority, 4, labels=False) == 3).values
    rural = d.ruca_primary == 10
    quarter = pd.qcut((d.pop_total / d.area_km2)[rural].rank(method="first"), 4, labels=False)

    def remove(mask):
        """Take away `share` of the buildings, roads and places, and of the individual facilities."""
        out = r.copy()
        out.loc[mask, PARTS] *= 1 - share
        if facilities is not None:
            gone = mask[facilities.own.astype(int)] & (rng.random(len(facilities.own)) < share)
            out = out.assign(**facilities.measure(~gone))
        return out

    def difference(s):
        return s[high].mean() - s[~high].mean()

    reduced, reduced_high = [remove(mask) for mask in draws], remove(high)
    rows = {}
    for name, method in methods.items():
        base, row = method(r), {}
        hidden = [method(x) for x in reduced]
        for part, label in zip(PARTS + ["score"], ["buildings", "roads", "places", "overall"]):
            row[f"find: {label}"] = np.mean([
                roc_auc_score(m[g[part].notna()], g[part].dropna()) for m, g in zip(draws, hidden)])
        road = base.road[rural].groupby(quarter).mean()
        row["rural road gap: sparsest"], row["rural road gap: densest"] = road[0], road[3]
        row["added minority gap seen"] = difference(method(reduced_high).score) - difference(base.score)
        rows[name] = row
    return pd.DataFrame(rows).T


def splits(d):
    X = np.zeros(len(d))
    return {
        "random 5-fold": list(KFold(5, shuffle=True, random_state=SEED).split(X)),
        "unseen counties": list(GroupKFold(5).split(X, groups=d.GEOID.str[:5])),
        "unseen region": [(np.where(d.region != r)[0], np.where(d.region == r)[0]) for r in ms.REGIONS]}


def cross_predict(d, targets, folds, model="GradBoost"):
    """Predict each tract with a model that did not train on it.

    `targets` is a table with one column per target. Returns the predictions and a table of
    RMSE and R2, averaged over the folds.
    """
    features = pd.read_csv(ms.REPO / "amlai_outputs/features_used.csv").iloc[:, 0].tolist()
    X, targets = d[features].astype(float), targets.astype(float)
    jobs = [(c, train, test) for c in targets for train, test in folds]
    results = Parallel(n_jobs=5)(
        delayed(ms.fit_predict)(model, X, targets[c].values, train, test) for c, train, test in jobs)
    pred, scores = pd.DataFrame(np.nan, index=d.index, columns=targets.columns), []
    for (c, _, test), p in zip(jobs, results):
        pred.loc[d.index[test], c] = p
        y = targets[c].values[test]
        ok = ~np.isnan(y)
        scores.append((c, mean_squared_error(y[ok], p[ok]) ** 0.5, r2_score(y[ok], p[ok])))
    return pred, pd.DataFrame(scores, columns=["target", "RMSE", "R2"]).groupby("target").mean()


def write_submission(name, sample, values, gaps):
    """Write submissions/<name>.csv in the sample format and check it.

    `values` holds the numbers to submit; `gaps` decides which parts are marked as defined.
    """
    columns = {c: ms.TARGETS[c] for c in PARTS} | {
        "fire": ("poi_gap_fire", "poi_defined_fire"), "schools": ("poi_gap_schools", "poi_defined_schools"),
        "places": ("poi_gap_cbp", "poi_defined_cbp")}
    out = sample.copy()
    out["coverage_gap_score"] = values["score"].values
    out["poi_gap_ems"], out["poi_defined_ems"] = 0.0, False
    for part, (value, flag) in columns.items():
        out[flag] = gaps[part].notna().values
        out[value] = np.where(out[flag], values[part], 0.0)
    numbers = [c for c in out if "_gap" in c]
    assert list(out.columns) == list(sample.columns) and out.GEOID.equals(sample.GEOID)
    assert out.notna().all().all() and out[numbers].stack().between(0, 1).all()
    out.to_csv(ms.REPO / f"submissions/{name}.csv", index=False)
    print(f"{name}: {len(out)} tracts, mean {out.coverage_gap_score.mean():.3f}, max {out.coverage_gap_score.max():.3f}")
