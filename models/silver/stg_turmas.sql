-- Padronização de identificadores para permitir cruzamentos confiáveis.
select upper(trim(id_turma)) as id_turma, cast(serie as integer) as serie, trim(oferta) as oferta
from {{ source('bronze','turmas') }}
