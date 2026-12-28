select case when year <= 2017 then '2015 to 2017' else '2023 to 2025' end as period, family, count(*) as papers, 100.0 * count(*) / sum(count(*)) over (partition by case when year <= 2017 then '2015 to 2017' else '2023 to 2025' end) as pct
from {{ ref('stg_papers') }} where region = 'Africa' and (year <= 2017 or year >= 2023) group by 1, 2
