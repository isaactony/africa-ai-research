"""Export the marts and the paper list to docs/data/ as CSV.

    python analysis/export.py

papers.csv lists every African AI paper by OpenAlex ID and DOI, with countries and measures but no names, so the study can
be repeated or corrected paper by paper.
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "share": "select definition, year, africa, world, world_any, round(africa_pct, 3) as africa_pct, round(africa_fractional_pct, 3) as africa_fractional_pct, round(africa_without_china_pct, 3) as africa_without_china_pct, round(china_pct, 2) as china_pct, round(india_pct, 2) as india_pct, round(usa_pct, 2) as usa_pct, round(unplaced_pct, 2) as unplaced_pct from marts.mart_share order by definition, year",
    "countries": "select * replace (round(ai_per_million, 3) as ai_per_million) from marts.mart_country order by country, year",
    "areas": "select * from marts.mart_area order by year", "per_person": "select * from marts.mart_person order by year",
    "partnerships": "select * from marts.mart_partnership order by year", "partners": "select * from marts.mart_partner order by period, papers desc, code",
    "leadership": "select * from marts.mart_leadership order by region, period", "team_size": "select * from marts.mart_team order by period, countries",
    "regions": "select * from marts.mart_collaboration_rate order by region", "impact": "select * from marts.mart_impact order by year",
    "subjects": "select * from marts.mart_family order by period, papers desc", "topics": "select * from reference.ai_topics order by topic_id",
    "validation": "select * from reference.validation order by work_id", "checks": "select check_name, finding from marts.mart_checks order by n",
    "papers": """select work_id, doi, type, year, topic, array_to_string(list_sort(countries), ' ') as countries, authors, round(home_fraction, 3) as african_share,
        has_partner_abroad, home_first as african_first, home_last as african_last, is_cut_short, citations, top10 from staging.stg_papers where region = 'Africa' order by year, work_id""",
}

if __name__ == "__main__":
    con = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True)
    for name, sql in TABLES.items():
        con.execute(f"copy ({sql}) to '{ROOT / 'docs' / 'data' / name}.csv' (header)")
        print(name, con.execute(f"select count(*) from ({sql})").fetchone()[0])
