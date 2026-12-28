-- Share of African AI papers among the most cited tenth of their field, type and year. The world average is 10 by design.
select year, count(*) as papers, 100.0 * avg(top10::int) as top10_pct, 100.0 * avg(top10::int) filter (where not has_partner_abroad) as alone_pct,
    100.0 * avg(top10::int) filter (where has_partner_abroad and home_first) as abroad_african_first_pct, 100.0 * avg(top10::int) filter (where has_partner_abroad and not home_first) as abroad_other_first_pct
from {{ ref('stg_papers') }} where region = 'Africa' group by 1
