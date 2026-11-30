-- Grão: estudante, disciplina, ano. Só pares completos medem evolução individual.
with p as (
 select id_aluno,id_disciplina,ano,serie,oferta,disciplina,
 max(nota) filter(where trimestre=1) as nota_1,
 max(nota) filter(where trimestre=2) as nota_2,
 max(nota) filter(where trimestre=3) as nota_3
 from {{ ref('stg_notas') }} group by all
)
select *, nota_3-nota_1 as variacao_1_3,
 case when nota_1 is not null and nota_3 is not null then nota_1<6 and nota_3>=6 end as recuperou
from p
