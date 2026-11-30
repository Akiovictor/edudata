-- Uma linha por registro bruto; preserva proveniência e identifica defeitos.
with n as (
 select upper(trim(id_aluno)) id_aluno, upper(trim(id_turma)) id_turma,
 upper(trim(id_disciplina)) id_disciplina, try_cast(ano as integer) ano,
 try_cast(trimestre as integer) trimestre, nota as nota_original,
 try_cast(replace(trim(nota),',','.') as double) nota,
 arquivo, cast(linha as integer) linha, origem
 from {{ source('bronze','notas') }}
), validacao as (
 select n.*, t.serie,t.oferta,d.disciplina,d.area,
 case when n.id_aluno is null or n.id_aluno='' then 'ALUNO_INVALIDO'
 when n.ano is null or n.ano<>2026 or n.trimestre is null or n.trimestre not in (1,2,3) then 'PERIODO_INVALIDO'
 when t.id_turma is null then 'TURMA_INVALIDA'
 when d.id_disciplina is null then 'DISCIPLINA_INVALIDA'
 when n.nota_original is null or trim(n.nota_original)='' then 'NAO_AVALIADO'
 when n.nota is null or not isfinite(n.nota) or n.nota<0 or n.nota>10 then 'NOTA_INVALIDA'
 else 'VALIDO' end status_base
 from n left join {{ ref('stg_turmas') }} t using(id_turma)
 left join {{ ref('stg_disciplinas') }} d using(id_disciplina)
), conflitos as (
 select *, count(distinct case when status_base='VALIDO' then nota end) over w as notas_distintas,
 count(distinct id_turma) over w as turmas_distintas,
 row_number() over(partition by id_aluno,id_disciplina,ano,trimestre,id_turma,status_base,nota order by arquivo,linha) as ordem
 from validacao
 window w as (partition by id_aluno,id_disciplina,ano,trimestre)
)
select *, case when status_base not in ('VALIDO','NAO_AVALIADO') then status_base
 when notas_distintas>1 or turmas_distintas>1 then 'CONFLITO'
 when ordem>1 then 'DUPLICADO'
 when status_base='NAO_AVALIADO' and notas_distintas=1 then 'AUSENCIA_SUPERADA'
 else status_base end as status
from conflitos
