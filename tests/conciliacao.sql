select 1 as erro where (select count(*) from {{ source('bronze','notas') }}) <> ((select count(*) from {{ ref('stg_notas') }})+(select count(*) from {{ ref('quarentena') }}))
