-- African first authorship on papers with partners abroad, early and late, by how many countries took part.
-- fixed_mix is the late period's rate had teams stayed as small as in the early one.
with x as (
    select case when year <= 2017 then '2015 to 2017' else '2023 to 2025' end as period, least(len(countries), 5) as countries, home_first
    from {{ ref('stg_papers') }} where region = 'Africa' and has_partner_abroad and authors > 1 and not is_cut_short and first_placed and (year <= 2017 or year >= 2023)
),
g as (select period, countries, count(*) as papers, 100.0 * avg(home_first::int) as african_first_pct, 1.0 * count(*) / sum(count(*)) over (partition by period) as mix from x group by 1, 2)
select g.*, sum(papers * african_first_pct) over (partition by period) / sum(papers) over (partition by period) as period_pct,
       (select sum(e.mix * l.african_first_pct) from g e join g l using (countries) where e.period = '2015 to 2017' and l.period = '2023 to 2025') as late_with_early_mix_pct
from g
