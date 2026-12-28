-- Who African researchers work with, by year. The four groups add up to every paper.
select year, count(*) as papers,
    count(*) filter (where not has_partner_abroad and n = 1) as one_country, count(*) filter (where not has_partner_abroad and n > 1) as several_african,
    count(*) filter (where has_partner_abroad and n = 1) as one_and_abroad, count(*) filter (where has_partner_abroad and n > 1) as several_and_abroad,
    count(*) filter (where has_dual_affiliation) as dual_affiliation
from (
    select p.*, (select greatest(count(*), 1) from {{ ref('african_countries') }} k where list_contains(p.countries, k.code)) as n
    from {{ ref('stg_papers') }} p where region = 'Africa'
) x group by 1
