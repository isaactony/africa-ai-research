# Is Africa falling further behind in AI research?

23,183 AI papers with an African author, 2015 to 2025, set against world counts and samples from six other regions.
OpenAlex, dbt on DuckDB, Python.

![Africa's share of the world's papers](docs/charts/share.png)

## What it found

- Africa's share of AI papers was 2.6% in 2015 and 2.6% in 2025. Its share of all research rose from 3.5% to 5.3%.
- Its share of the most cited tenth of AI papers rose from 1.0% to 2.2%.
- Sub-Saharan Africa went from 0.5% to 1.1% of the world's AI papers, and North Africa from 2.1% to 1.6%.
- On papers with partners abroad, Africans were first author on 76% in 2015 to 2017 and 54% in 2023 to 2025. Larger teams
  explain about a quarter of the fall. The European Union is at 49% and the United States at 36%.

## Definitions

| Choice | Rule |
| --- | --- |
| AI | 42 OpenAlex topics, by primary topic (`dbt/seeds/ai_topics.csv`) |
| Papers | Articles, reviews and conference papers, 2015 to 2025, not retracted. No preprints |
| African | At least one author with an affiliation in one of 54 countries (`dbt/seeds/african_countries.csv`) |
| Share | Of papers with at least one known country, because the share with none fell from 24% to 10% |
| Most cited | Top tenth by OpenAlex's normalised percentile (field, type and year) |
| Leading | First or last author. An author with affiliations in and outside Africa counts as African |
| Partner regions | Random samples of 2,000 papers each, 2023 to 2025, seed 47 |

`mart_share` repeats the main result under OpenAlex's own AI label, in core sources only, with credit split between
authors, and without papers involving China. `CONTROLS` in the collector were added after the main result, to test it.

## Known weaknesses

- Affiliations are missing or wrong on some papers, and work not in English is under-represented.
- OpenAlex's lists stop at 100 authors, so 8 longer papers are left out of who leads.
- `validation.csv` holds 120 titles judged by reading them, with the help of an AI assistant. Disagreements are welcome.
- 2025 papers are still being added.

## Run it

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
python ingest/openalex.py africa && python ingest/openalex.py counts && python ingest/openalex.py compare
.venv/bin/python ingest/load_raw.py && (cd dbt && ../.venv/bin/dbt build --profiles-dir .)
.venv/bin/python analysis/export.py && .venv/bin/python analysis/charts.py
```

The collector uses about 500 requests of OpenAlex's free daily allowance and caches every response. `ingest/load_raw.py`
also needs `data/raw/worldbank.json`, made by `python ingest/worldbank.py`.

## Sources

[OpenAlex](https://openalex.org/) (CC0), collected 28 December 2026. [World Bank](https://data.worldbank.org/) population (CC BY 4.0).
