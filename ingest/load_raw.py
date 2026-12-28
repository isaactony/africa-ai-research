"""Load the collected files into warehouse.duckdb.

    python ingest/load_raw.py

Full records become one row per paper and one row per authorship. No author names are present in the files.
"""
import json
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def papers(works, sample):
    p, a = [], []
    for w in works:
        wid, pct = w["id"].split("/")[-1], w.get("citation_normalized_percentile") or {}
        t, src = w.get("primary_topic") or {}, w.get("primary_location") or {}
        p.append((sample, w.get("region"), wid, w.get("doi"), w.get("title"), w["type"], w["publication_year"], w.get("language"), (t.get("id") or "").split("/")[-1],
                  w.get("cited_by_count"), w.get("fwci"), pct.get("value"), pct.get("is_in_top_10_percent"), src.get("source"), src.get("is_core")))
        for i, x in enumerate(w["authorships"]):
            a.append((sample, w.get("region"), wid, i, x["position"], x["corresponding"], x["countries"], [y[1] for y in x["institutions"]], [y[2] for y in x["institutions"]]))
    return (pd.DataFrame(p, columns=["sample", "region", "work_id", "doi", "title", "type", "year", "language", "topic_id", "citations", "fwci", "percentile", "top10", "source", "is_core"]),
            pd.DataFrame(a, columns=["sample", "region", "work_id", "author_no", "position", "corresponding", "countries", "institutions", "institution_countries"]))


if __name__ == "__main__":
    counts = pd.DataFrame(json.loads((RAW / "counts.json").read_text()), columns=["definition", "year", "code", "papers"])
    wb = pd.DataFrame(json.loads((RAW / "worldbank.json").read_text()))
    p1, a1 = papers(json.loads((RAW / "africa_works.json").read_text()), "africa")
    p2, a2 = papers(json.loads((RAW / "compare_works.json").read_text()), "compare")
    works, authorships = pd.concat([p1, p2]), pd.concat([a1, a2])
    with duckdb.connect(str(ROOT / "warehouse.duckdb")) as con:
        con.execute("create schema if not exists raw")
        for t in ("counts", "wb", "works", "authorships"):
            con.execute(f"create or replace table raw.{t} as select * from {t}")
            print(t, con.execute(f"select count(*) from raw.{t}").fetchone()[0])
