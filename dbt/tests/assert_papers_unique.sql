select region, work_id from {{ ref('stg_papers') }} group by 1, 2 having count(*) > 1
