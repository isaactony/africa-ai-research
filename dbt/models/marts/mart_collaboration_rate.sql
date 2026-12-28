-- How often each region's papers have a partner abroad, 2023 to 2025.
select region, count(*) as papers, 100.0 * avg(has_partner_abroad::int) as abroad_pct, 100.0 * 1.96 * sqrt(avg(has_partner_abroad::int) * (1 - avg(has_partner_abroad::int)) / count(*)) as margin,
       100.0 * avg(top10::int) as top10_pct, 100.0 * avg(top10::int) filter (where has_partner_abroad) as top10_abroad_pct, 100.0 * avg(top10::int) filter (where not has_partner_abroad) as top10_alone_pct
from {{ ref('stg_papers') }} where year between 2023 and 2025 group by 1
