-- AI papers per million people, Africa against the world.
select s.year, 1e6 * max(s.africa) / sum(k.population) as africa_per_million, 1e6 * max(s.world) / max(w.value) as world_per_million,
       100.0 * sum(k.population) / max(w.value) as africa_population_pct
from {{ ref('mart_share') }} s join {{ ref('mart_country') }} k using (year)
join {{ source('raw', 'wb') }} w on w.year = s.year and w.name = 'World' and w.indicator = 'SP.POP.TOTL'
where s.definition = 'ai' group by 1
