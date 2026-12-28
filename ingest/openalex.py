"""Collect what the study needs from the OpenAlex API, politely and once.

    python ingest/openalex.py counts      world and country counts, by year and definition
    python ingest/openalex.py africa      every AI paper with an African affiliation (one row per author, no names)
    python ingest/openalex.py compare     random samples of AI papers from other regions, for the leadership comparison

Every response is saved under data/raw/cache, so a rerun costs nothing and the exact inputs can be checked. The free
allowance is about 1,000 requests a day. The script stops cleanly when it is nearly used and picks up where it left off.
Author names are dropped before anything is written.
"""
import csv
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "raw" / "cache"
YEARS = range(2015, 2026)
KINDS = "type:article|review|conference-paper,is_retracted:false"
TOPICS = "primary_topic.id:" + "|".join(r["topic_id"] for r in csv.DictReader(open(ROOT / "dbt/seeds/ai_topics.csv")))
AFRICA = "authorships.countries:" + "|".join(r["code"] for r in csv.DictReader(open(ROOT / "dbt/seeds/african_countries.csv")))
DEFINITIONS = {
    "ai": TOPICS,                                             # the study's own list of 42 topics
    "ai_openalex": "primary_topic.subfield.id:1702",          # OpenAlex's "Artificial Intelligence" label as it stands
    "ai_core": TOPICS + ",primary_location.source.is_core:true",  # the list, in core journals and proceedings only
    "ai_top10": TOPICS + ",citation_normalized_percentile.is_in_top_10_percent:true",  # the most cited tenth of its field, type and year
    "all": None,                                              # every subject
}
# Shares only, to test whether the gap between AI and other subjects is real or comes from which journals are covered.
CONTROLS = {
    "all_core": "primary_location.source.is_core:true",       # every subject, core journals and proceedings only
    "computing": "primary_topic.field.id:17",                 # all of computer science, AI included
    "all_top10": "citation_normalized_percentile.is_in_top_10_percent:true",  # the most cited tenth, every subject
}


def slim(body):
    """Keep only what the study uses from full records. Names of people never reach the disk."""
    if "results" not in body or not body["results"] or "authorships" not in body["results"][0]:
        return body
    for w in body["results"]:
        w["authorships"] = [{"position": a["author_position"], "corresponding": a.get("is_corresponding"), "countries": a.get("countries") or [],
                             "institutions": [[i["id"].split("/")[-1], i["display_name"], i.get("country_code")] for i in a.get("institutions") or []]}
                            for a in w["authorships"]]
        src = ((w.get("primary_location") or {}).get("source") or {})
        w["primary_location"] = {"source": src.get("display_name"), "source_id": src.get("id"), "is_core": src.get("is_core")}
    return body


def get(path, **params):
    url = f"https://api.openalex.org/{path}?" + urllib.parse.urlencode(sorted(params.items()))
    file = CACHE / f"{hashlib.sha256(url.encode()).hexdigest()[:24]}.json.gz"
    if file.exists():
        return json.loads(gzip.decompress(file.read_bytes()))["body"]
    for wait in (0.15, 5, 20, 60):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    data = gzip.decompress(data)
                body, left = slim(json.loads(data)), int(r.headers.get("X-RateLimit-Remaining", 999))
            CACHE.mkdir(parents=True, exist_ok=True)
            file.write_bytes(gzip.compress(json.dumps({"url": url, "fetched": time.strftime("%Y-%m-%d"), "body": body}).encode()))
            get.left = left
            if left < 25:
                raise SystemExit("Daily allowance nearly used. Run again tomorrow to continue.")
            return body
        except urllib.error.HTTPError as e:
            if e.code == 429:
                if int(e.headers.get("X-RateLimit-Remaining") or 0) < 1:
                    raise SystemExit("Daily allowance used. Run again tomorrow to continue.")
                time.sleep(min(int(e.headers.get("Retry-After") or 5), 60))  # too fast for a moment, not used up
            last = f"{e.code} {e.read()[:200]}"
        except (OSError, ValueError) as e:
            last = repr(e)
    raise SystemExit(f"{last}\n{url}")


def save(name, rows):
    path = ROOT / "data" / "raw" / f"{name}.json"
    path.write_text(json.dumps(rows))
    print(f"{name}: {len(rows):,} rows, {getattr(get, 'left', '?')} requests left today", flush=True)


def grouped(filters, by):
    """Counts by group. OpenAlex returns the 200 largest groups at most, so when a list of countries is that long the
    African ones are asked for again on their own."""
    groups = {g["key"].split("/")[-1]: g["count"] for g in get("works", filter=filters, group_by=by, **{"per-page": 200})["group_by"]}
    if len(groups) >= 200 and by == "authorships.countries":
        ours = AFRICA.split(":")[1].split("|")
        for g in get("works", filter=f"{filters},{AFRICA}", group_by=by, **{"per-page": 200})["group_by"]:
            if (code := g["key"].split("/")[-1]) in ours:
                groups[code] = g["count"]
    return list(groups.items())


def counts():
    rows = []
    for name, d in DEFINITIONS.items():
        base = ",".join(x for x in (d, KINDS) if x)
        span = f"publication_year:{YEARS[0]}-{YEARS[-1]}"
        for known, f in (("any", ""), ("known", ",countries_distinct_count:>0")):
            rows += [(name, int(y), f"WORLD_{known}", n) for y, n in grouped(f"{base},{span}{f}", "publication_year")]
        for y in YEARS:
            rows += [(name, y, c, n) for c, n in grouped(f"{base},publication_year:{y}", "authorships.countries")]
            rows.append((name, y, "AFRICA", get("works", filter=f"{base},publication_year:{y},{AFRICA}", **{"per-page": 1, "select": "id"})["meta"]["count"]))
        print(name, getattr(get, "left", "?"), flush=True)
    for name, d in CONTROLS.items():
        base, span = f"{d},{KINDS}", f"publication_year:{YEARS[0]}-{YEARS[-1]}"
        for code, f in (("WORLD_any", ""), ("WORLD_known", ",countries_distinct_count:>0"), ("AFRICA", f",{AFRICA}")):
            rows += [(name, int(y), code, n) for y, n in grouped(f"{base},{span}{f}", "publication_year")]
        print(name, getattr(get, "left", "?"), flush=True)
    save("counts", rows)


FIELDS = "id,doi,title,type,publication_year,language,primary_topic,cited_by_count,fwci,citation_normalized_percentile,authorships,primary_location"


def africa():
    works = []
    for y in YEARS:
        page, n, ids = 1, 0, set()
        while True:
            b = get("works", filter=f"{TOPICS},{KINDS},publication_year:{y},{AFRICA}", select=FIELDS, sort="publication_date,doi", page=page, **{"per-page": 200})
            works += b["results"]
            n += len(b["results"])
            ids |= {w["id"] for w in b["results"]}
            if not b["results"] or n >= b["meta"]["count"]:
                break
            page += 1
        if n != b["meta"]["count"] or len(ids) != n:
            raise SystemExit(f"{y}: got {n} rows and {len(ids)} papers, expected {b['meta']['count']}")
        print(y, n, get.left if hasattr(get, "left") else "cached", flush=True)
    save("africa_works", works)


REGIONS = {"China": "CN", "India": "IN", "United States": "US", "European Union": "AT|BE|BG|HR|CY|CZ|DK|EE|FI|FR|DE|GR|HU|IE|IT|LV|LT|LU|MT|NL|PL|PT|RO|SK|SI|ES|SE",
           "Latin America": "AR|BO|BR|CL|CO|CR|CU|DO|EC|GT|HN|MX|NI|PA|PE|PY|SV|UY|VE", "Southeast Asia": "BN|ID|KH|LA|MM|MY|PH|SG|TH|TL|VN"}


def compare():
    out = []
    for region, codes in REGIONS.items():
        for page in range(1, 11):
            b = get("works", filter=f"{TOPICS},{KINDS},publication_year:2023-2025,authorships.countries:{codes}", select=FIELDS, sample=2000, seed=47, page=page, **{"per-page": 200})
            out += [dict(w, region=region) for w in b["results"]]
        print(region, len(out), flush=True)
    save("compare_works", out)


if __name__ == "__main__":
    {"counts": counts, "africa": africa, "compare": compare}[sys.argv[1]]()
