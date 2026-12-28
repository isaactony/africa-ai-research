-- Every year's collected papers must equal the count OpenAlex gives for the same query.
select s.year, s.africa, a.n from {{ ref('mart_share') }} s join (select year, count(*) as n from {{ ref('stg_papers') }} where region = 'Africa' group by 1) a using (year)
where s.definition = 'ai' and a.n <> s.africa
