-- Grão: estudante, disciplina, ano e trimestre; ausência não equivale a zero.
select id_aluno,id_turma,id_disciplina,ano,trimestre,nota,serie,oferta,disciplina,area,origem,status,
 concat_ws('|',id_aluno,id_disciplina,ano,trimestre) as chave_nota
from {{ ref('notas_classificadas') }} where status in ('VALIDO','NAO_AVALIADO')
