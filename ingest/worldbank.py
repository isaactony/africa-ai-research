"""Download population and income from the World Bank.

    python ingest/worldbank.py
"""
import json
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
rows = []
for indicator in ("SP.POP.TOTL", "NY.GDP.MKTP.PP.KD"):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?format=json&date=2015:2025&per_page=20000"
    meta, data = json.load(urllib.request.urlopen(url, timeout=60))
    if meta["pages"] != 1:
        raise SystemExit("more than one page")
    rows += [{"indicator": indicator, "iso3": r["countryiso3code"], "code": r["country"]["id"], "name": r["country"]["value"], "year": int(r["date"]),
              "value": r["value"]} for r in data if r["value"] is not None]
RAW.mkdir(parents=True, exist_ok=True)
(RAW / "worldbank.json").write_text(json.dumps(rows))
print(f"{len(rows):,} rows")
