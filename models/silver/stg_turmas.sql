
-- ============================================================
-- EDUDATA 2.0
-- Camada Silver: padronização do cadastro de turmas
-- ============================================================
--
-- GRÃO ESPERADO:
-- Uma linha por identificador de turma.
--
-- OBJETIVO:
-- Disponibilizar informações cadastrais consistentes
-- para o relacionamento com as notas dos estudantes.
-- ============================================================

select

    -- Remove espaços nas extremidades e padroniza o
    -- identificador da turma em letras maiúsculas.
    --
    -- A normalização permite relacionamentos consistentes
    -- com os identificadores presentes nas fontes de notas.
    upper(trim(id_turma)) as id_turma,

    -- Converte a série escolar para um número inteiro,
    -- permitindo ordenação, filtros e agrupamentos
    -- adequados nas análises gerenciais.
    --
    -- A tipagem garante uma representação numérica
    -- consistente da série escolar.
    cast(serie as integer) as serie,

    -- Remove espaços nas extremidades do nome da oferta,
    -- evitando a criação de grupos analíticos distintos
    -- por diferenças textuais desnecessárias.
    trim(oferta) as oferta

from {{ source('bronze', 'turmas') }}
