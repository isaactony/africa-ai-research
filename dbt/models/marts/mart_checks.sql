with s as (select * from {{ ref('mart_share') }}), p as (select * from {{ ref('stg_papers') }} where region = 'Africa'), v as (select * from {{ ref('validation') }})
select 1 as n, 'African AI papers collected, 2015 to 2025' as check_name, count(*)::varchar as finding from p
union all select 2, 'Yearly totals that match OpenAlex''s own count', count(*) filter (where a.n = s.africa) || ' of ' || count(*) from s join (select year, count(*) as n from p group by 1) a using (year) where s.definition = 'ai'
union all select 3, 'Titles read to check they are about AI: clearly, borderline, not', count(*) filter (where about_ai = 'yes') || ', ' || count(*) filter (where about_ai = 'borderline') || ', ' || count(*) filter (where about_ai = 'no') from v
union all select 4, 'World AI papers with no known country, 2015 and 2025', round(max(unplaced_pct) filter (where year = 2015), 1) || '% and ' || round(max(unplaced_pct) filter (where year = 2025), 1) || '%' from s where definition = 'ai'
union all select 5, 'African papers where the first author''s country is known', round(100.0 * avg(first_placed::int), 1) || '%' from p
union all select 6, 'African papers where every author''s country is known', round(100.0 * avg((authors = authors_placed)::int), 1) || '%' from p
union all select 7, 'Sub-Saharan share of AI papers in 2024 (Stanford AI Index 2026: 0.83% of a total that is 37% unknown region, so 1.3% of the known)', round(max(sub_saharan_pct), 2) || '%' from {{ ref('mart_area') }} where year = 2024
union all select 8, 'African papers with 100 or more authors, left out of who leads', count(*) filter (where is_cut_short)::varchar from p
