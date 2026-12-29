"""Count Overture buildings, named-road km and places per Census tract for one region.

Same method as section 2 of AMLAI_coverage_gap_v3.ipynb.
Usage: python scripts/overture_features.py eastern-wa outputs/overture_features_eastern-wa.csv
"""
import sys

import duckdb

BUCKET = "s3://us-west-2.opendata.source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge"


def overture_features(region):
    ref = f"{BUCKET}/reference/{region}/{region}-overture"
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;")
    con.execute("SET s3_region='us-west-2'; SET s3_access_key_id=''; SET s3_secret_access_key='';")
    con.execute(f"""CREATE TABLE tracts AS SELECT GEOID, geometry
        FROM '{BUCKET}/strata/{region}/{region}-census-tracts.parquet'""")
    out = con.sql("""SELECT GEOID, ST_Area(ST_Transform(geometry, 'EPSG:4326', 'EPSG:5070',
        always_xy := true)) / 1e6 AS area_km2 FROM tracts""").df()
    queries = [
        f"""SELECT t.GEOID, count(*) AS ov_buildings FROM '{ref}-buildings.parquet' b
            JOIN tracts t ON ST_Within(ST_Centroid(b.geometry), t.geometry) GROUP BY 1""",
        f"""SELECT t.GEOID, sum(ST_Length(ST_Transform(r.geometry, 'EPSG:4326', 'EPSG:5070',
            always_xy := true))) / 1000 AS ov_named_road_km FROM '{ref}-roads.parquet' r
            JOIN tracts t ON ST_Within(ST_Centroid(r.geometry), t.geometry)
            WHERE r.class IN ('motorway', 'trunk', 'primary', 'secondary') GROUP BY 1""",
        f"""SELECT t.GEOID, count(*) AS ov_pois FROM '{ref}-pois.parquet' p
            JOIN tracts t ON ST_Within(p.geometry, t.geometry) GROUP BY 1""",
    ]
    for q in queries:
        out = out.merge(con.sql(q).df(), on="GEOID", how="left")
    out = out.fillna({"ov_buildings": 0, "ov_named_road_km": 0, "ov_pois": 0})
    return out.assign(region=region).sort_values("GEOID")


if __name__ == "__main__":
    region, path = sys.argv[1:3]
    df = overture_features(region)
    df.to_csv(path, index=False)
    print(region, len(df), "tracts\n", df.describe().T.round(2))
