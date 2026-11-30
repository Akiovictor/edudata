select upper(trim(id_disciplina)) as id_disciplina, trim(disciplina) as disciplina, trim(area) as area
from {{ source('bronze','disciplinas') }}
