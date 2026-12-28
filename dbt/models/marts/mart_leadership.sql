-- Who leads papers written with partners abroad: Africa for every year, and each comparison region for 2023 to 2025.
-- Papers with one author or an unplaced lead author are left out of the matching measure. The interval is for a random
-- sample. Africa's figures are a full count, so its interval only describes year to year noise.
with p as (select * from {{ ref('stg_papers') }} where has_partner_abroad and authors > 1 and not is_cut_short),
g as (
    select region, year::varchar as period, * exclude (region, year) from p where region = 'Africa'
    union all select region, '2023 to 2025', * exclude (region, year) from p where year between 2023 and 2025
),
r as (
    select region, period, count(*) as papers, avg(home_first::int) filter (where first_placed) as f, count(*) filter (where first_placed) as fn,
        avg(home_last::int) filter (where last_placed) as l, count(*) filter (where last_placed) as ln,
        avg(home_corresponding::int) filter (where corresponding_placed) as c, count(*) filter (where corresponding_placed) as cn,
        avg((home_first or home_last)::int) filter (where first_placed and last_placed) as either, avg(home_first_only::int) filter (where first_placed) as f_only,
        avg(home_fraction) as home_fraction
    from g group by 1, 2
)
select region, period, papers, 100 * f as first_pct, 100 * 1.96 * sqrt(f * (1 - f) / fn) as first_margin, 100 * l as last_pct, 100 * 1.96 * sqrt(l * (1 - l) / ln) as last_margin,
       100 * c as corresponding_pct, 100 * either as first_or_last_pct, 100 * f_only as first_only_home_pct, 100 * home_fraction as average_home_share_pct
from r
