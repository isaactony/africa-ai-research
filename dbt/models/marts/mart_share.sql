-- Africa's share of the world's papers under each definition. The base is papers with at least one known country, because
-- the share with none has been falling, which would make every region seem to rise.
with c as (select definition, year, max(papers) filter (where code = 'AFRICA') as africa, max(papers) filter (where code = 'WORLD_known') as world,
                  max(papers) filter (where code = 'WORLD_any') as world_any, max(papers) filter (where code = 'CN') as china, max(papers) filter (where code = 'IN') as india,
                  max(papers) filter (where code = 'US') as usa
           from {{ source('raw', 'counts') }} group by 1, 2),
f as (select year, sum(home_fraction) as fractional, count(*) filter (where list_contains(countries, 'CN')) as with_china from {{ ref('stg_papers') }} where region = 'Africa' group by 1)
select c.*, 100.0 * africa / world as africa_pct, 100.0 * china / world as china_pct, 100.0 * india / world as india_pct, 100.0 * usa / world as usa_pct,
       100.0 * (world_any - world) / world_any as unplaced_pct,
       case when definition = 'ai' then 100.0 * f.fractional / world end as africa_fractional_pct,
       case when definition = 'ai' then 100.0 * (africa - f.with_china) / (world - china) end as africa_without_china_pct
from c left join f using (year)
