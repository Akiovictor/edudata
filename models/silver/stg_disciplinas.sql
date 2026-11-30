
-- ============================================================
-- EDUDATA 2.0
-- Camada Silver: padronização do cadastro de disciplinas
-- ============================================================
--
-- GRÃO ESPERADO:
-- Uma linha por identificador de disciplina.
--
-- OBJETIVO:
-- Disponibilizar um cadastro padronizado para os cruzamentos
-- com os registros de notas e as análises acadêmicas.
-- ============================================================

select

    -- Remove espaços nas extremidades e padroniza o
    -- identificador em letras maiúsculas, evitando falhas
    -- de relacionamento causadas por diferenças textuais.
    upper(trim(id_disciplina)) as id_disciplina,

    -- Remove espaços desnecessários nas extremidades do
    -- nome da disciplina, preservando sua nomenclatura.
    trim(disciplina) as disciplina,

    -- Remove espaços nas extremidades da área de conhecimento,
    -- evitando agrupamentos distintos por diferenças textuais
    -- decorrentes desses espaços.
    trim(area) as area

from {{ source('bronze', 'disciplinas') }}
