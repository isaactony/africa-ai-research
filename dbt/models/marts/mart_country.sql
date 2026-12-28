-- Papers by African country and year, against population.
select c.code, s.country, s.area, c.year,
       max(c.papers) filter (where c.definition = 'ai') as ai_papers, max(c.papers) filter (where c.definition = 'all') as all_papers,
       max(c.papers) filter (where c.definition = 'ai_top10') as ai_top10, max(p.value) as population,
       1e6 * max(c.papers) filter (where c.definition = 'ai') / max(p.value) as ai_per_million
from {{ source('raw', 'counts') }} c join {{ ref('african_countries') }} s using (code)
left join {{ source('raw', 'wb') }} p on p.code = c.code and p.year = c.year and p.indicator = 'SP.POP.TOTL'
group by 1, 2, 3, 4
