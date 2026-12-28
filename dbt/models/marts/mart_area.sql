-- North and sub-Saharan Africa as shares of the world's AI papers. A paper from both areas counts once in each.
with w as (
    select p.work_id, p.year, bool_or(k.area = 'Sub-Saharan Africa') as ssa, bool_or(k.area = 'North Africa') as north
    from {{ ref('stg_papers') }} p join {{ ref('african_countries') }} k on list_contains(p.countries, k.code) where p.region = 'Africa' group by 1, 2
)
select w.year, count(*) filter (where ssa) as sub_saharan, count(*) filter (where north) as north_africa, max(s.world) as world,
       100.0 * count(*) filter (where ssa) / max(s.world) as sub_saharan_pct, 100.0 * count(*) filter (where north) / max(s.world) as north_africa_pct
from w join {{ ref('mart_share') }} s on s.year = w.year and s.definition = 'ai' group by 1
