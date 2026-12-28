-- The countries outside Africa that appear most often on African papers, early and late, and who leads those papers.
with x as (select work_id, year, home_first, home_last, first_placed, last_placed, unnest(countries) as code from {{ ref('stg_papers') }} where region = 'Africa' and has_partner_abroad and not is_cut_short)
select code, case when year <= 2017 then '2015 to 2017' when year >= 2023 then '2023 to 2025' end as period, count(*) as papers,
       100.0 * avg(home_first::int) filter (where first_placed) as african_first_pct, 100.0 * avg(home_last::int) filter (where last_placed) as african_last_pct
from x where code not in (select code from {{ ref('african_countries') }}) and (year <= 2017 or year >= 2023) group by 1, 2
