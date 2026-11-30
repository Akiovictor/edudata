select * from {{ ref('stg_notas') }} where nota is not null and (nota<0 or nota>10 or not isfinite(nota))
