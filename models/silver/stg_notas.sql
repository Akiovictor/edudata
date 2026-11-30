
-- ============================================================
-- EDUDATA 2.0
-- Camada Silver: registros de notas tratados
-- ============================================================
--
-- GRÃO:
-- Uma linha por estudante, disciplina, ano e trimestre.
--
-- OBJETIVO:
-- Disponibilizar registros classificados e consistentes
-- para a construção dos indicadores da camada Gold.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Registros inválidos não integram a base tratada.
-- 2. Ausência de avaliação não equivale a nota zero.
-- 3. Cada avaliação possui uma chave acadêmica composta.
-- ============================================================

select

    -- Identificadores necessários à rastreabilidade
    -- e aos relacionamentos acadêmicos.
    id_aluno,
    id_turma,
    id_disciplina,

    -- Dimensões temporais utilizadas nas análises.
    ano,
    trimestre,

    -- Nota previamente tratada e validada.
    -- Valores ausentes permanecem nulos.
    nota,

    -- Dimensões utilizadas nos recortes gerenciais.
    serie,
    oferta,
    disciplina,
    area,

    -- Informações de origem e classificação do registro.
    origem,
    status,

    -- Chave acadêmica composta conforme o grão do modelo.
    --
    -- A turma não integra a chave porque o estudante deve
    -- possuir somente um registro tratado por disciplina,
    -- ano e trimestre.
    --
    -- Associações conflitantes a turmas distintas são
    -- tratadas anteriormente em notas_classificadas.
    --
    -- A chave permite verificar a unicidade por meio
    -- dos testes automatizados do dbt.

    concat_ws(
        '|',
        id_aluno,
        id_disciplina,
        ano,
        trimestre
    ) as chave_nota

from {{ ref('notas_classificadas') }}

-- Mantém registros válidos e registros não avaliados.
--
-- Os não avaliados são preservados para monitoramento
-- da cobertura das avaliações, mas não devem integrar
-- o denominador de estudantes efetivamente avaliados.
--
-- As demais classificações são destinadas à quarentena.

where status in ('VALIDO', 'NAO_AVALIADO')
