-- One row per author of a paper. home_share is how much of the author's listed affiliation is in the region studied: an
-- author who lists one university in Egypt and one in Saudi Arabia counts half for Africa.
with home as (
    select 'africa' as sample, null as region, list(code) as codes from {{ ref('african_countries') }}
    union all select 'compare', 'China', ['CN'] union all select 'compare', 'India', ['IN'] union all select 'compare', 'United States', ['US']
    union all select 'compare', 'European Union', ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE']
    union all select 'compare', 'Latin America', ['AR','BO','BR','CL','CO','CR','CU','DO','EC','GT','HN','MX','NI','PA','PE','PY','SV','UY','VE']
    union all select 'compare', 'Southeast Asia', ['BN','ID','KH','LA','MM','MY','PH','SG','TH','TL','VN']
)
select a.sample, coalesce(a.region, 'Africa') as region, a.work_id, a.author_no, a.position, a.corresponding, a.countries,
       len(a.countries) > 0 as has_country,
       case when len(a.countries) > 0 then len(list_filter(a.countries, lambda c: list_contains(h.codes, c)))::double / len(a.countries) end as home_share
from {{ source('raw', 'authorships') }} a join home h on h.sample = a.sample and h.region is not distinct from a.region
