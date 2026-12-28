-- One row per paper and region, with who took part and who led. Leading means first author, or last author, who in
-- computing is usually the senior one. A paper with one author has both roles filled by the same person. OpenAlex gives the
-- first 100 authors in its lists, so on longer papers (is_cut_short) the last author is unknown and the African one may be
-- missing. Those are kept in the totals and left out of who leads.
with a as (
    select sample, region, work_id, count(*) as authors, count(*) filter (where has_country) as authors_placed,
        avg(home_share) as home_fraction,
        max(home_share) filter (where position = 'first') as first_home, max(home_share) filter (where position = 'last') as last_home,
        max(home_share) filter (where corresponding) as corresponding_home,
        bool_or(home_share > 0 and home_share < 1) as has_dual_affiliation,
        list_distinct(flatten(list(countries))) as countries
    from {{ ref('stg_authors') }} group by all
)
select w.sample, coalesce(w.region, 'Africa') as region, w.work_id, w.doi, w.title, w.type, w.year, w.language, t.topic, t.family,
    w.citations, w.percentile, coalesce(w.top10, false) as top10, w.source, coalesce(w.is_core, false) as is_core,
    a.authors, a.authors_placed, a.home_fraction, a.countries, a.has_dual_affiliation,
    a.home_fraction < 1 as has_partner_abroad, a.authors >= 100 as is_cut_short,
    coalesce(a.first_home, 0) > 0 as home_first,
    coalesce(a.last_home, case when a.authors = 1 then a.first_home end, 0) > 0 as home_last,
    coalesce(a.first_home, 0) = 1 as home_first_only,
    a.first_home is not null as first_placed,
    coalesce(a.last_home, case when a.authors = 1 then a.first_home end) is not null as last_placed,
    a.corresponding_home is not null as corresponding_placed, coalesce(a.corresponding_home, 0) > 0 as home_corresponding
from {{ source('raw', 'works') }} w
join a on a.sample = w.sample and a.region = coalesce(w.region, 'Africa') and a.work_id = w.work_id
left join {{ ref('ai_topics') }} t using (topic_id)
