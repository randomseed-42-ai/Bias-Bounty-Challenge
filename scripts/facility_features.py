"""Locate Overture fire stations, EMS and schools, and a point inside each tract.

Categories are the exact `categories.primary` values listed in the dataset README.
Coordinates are in km (EPSG:5070), so distances can be calculated directly.
Writes outputs/facility_points.csv (one row per facility) and outputs/tract_points.csv.
Usage: python scripts/facility_features.py
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "outputs"

BUCKET = "s3://us-west-2.opendata.source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge"
REGIONS = ["northern-ca", "eastern-ok", "maricopa-az", "south-central-tx", "eastern-wa"]
TYPES = {
    "fire": ["fire_department"],
    "ems": ["ambulance_and_ems_services"],
    "schools": ["elementary_school", "middle_school", "high_school", "school", "private_school", "public_school"],
}


def facility_points(region):
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial; SET threads=3;")
    con.execute("SET s3_region='us-west-2'; SET s3_access_key_id=''; SET s3_secret_access_key='';")
    con.execute(f"""CREATE TABLE tracts AS SELECT GEOID, geometry
        FROM '{BUCKET}/strata/{region}/{region}-census-tracts.parquet'""")
    cats = ", ".join(f"'{c}'" for names in TYPES.values() for c in names)
    con.execute(f"""CREATE TABLE places AS SELECT id, categories.primary AS cat, geometry
        FROM '{BUCKET}/reference/{region}/{region}-overture-pois.parquet' WHERE categories.primary IN ({cats})""")
    to_km = "ST_Transform({}, 'EPSG:4326', 'EPSG:5070', always_xy := true)"
    tracts = con.sql(f"""SELECT GEOID, ST_X(p) / 1000 AS x, ST_Y(p) / 1000 AS y FROM
        (SELECT GEOID, {to_km.format('ST_PointOnSurface(geometry)')} AS p FROM tracts) ORDER BY GEOID""").df()
    # Facilities outside every tract are kept (blank GEOID): they still count for distance.
    places = con.sql(f"""SELECT cat, any_value(GEOID) AS GEOID, any_value(ST_X(q)) / 1000 AS x, any_value(ST_Y(q)) / 1000 AS y
        FROM (SELECT p.id, p.cat, t.GEOID, {to_km.format('p.geometry')} AS q
              FROM places p LEFT JOIN tracts t ON ST_Within(p.geometry, t.geometry)) GROUP BY id, cat ORDER BY id""").df()
    kind = {c: name for name, names in TYPES.items() for c in names}
    places.insert(0, "type", places.pop("cat").map(kind))
    return places.assign(region=region), tracts.assign(region=region)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(facility_points, REGIONS))
    for name, tables in zip(("facility_points", "tract_points"), zip(*parts)):
        df = pd.concat(tables, ignore_index=True)
        df.round(3).to_csv(OUT / f"{name}.csv", index=False)
        print(name, len(df))
