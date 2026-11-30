
-- ============================================================
-- EDUDATA 2.0
-- Camada Silver: classificação e qualidade dos registros de notas
-- ============================================================
--
-- GRÃO:
-- Uma linha por registro bruto recebido da fonte de notas.
--
-- OBJETIVO:
-- Padronizar, tipar e classificar os registros, preservando
-- os dados originais necessários à auditoria e à rastreabilidade.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Não converter ausência de nota em zero.
-- 2. Não escolher arbitrariamente entre registros conflitantes.
-- 3. Manter somente a primeira ocorrência das duplicatas.
-- 4. Preservar a proveniência dos registros problemáticos.
--
-- As classificações produzidas neste modelo serão utilizadas
-- pelos modelos de notas tratadas, quarentena e qualidade.
-- ============================================================

with n as (

    select

        -- Padroniza identificadores para evitar diferenças
        -- artificiais decorrentes de espaços e letras minúsculas.
        upper(trim(id_aluno)) as id_aluno,
        upper(trim(id_turma)) as id_turma,
        upper(trim(id_disciplina)) as id_disciplina,

        -- Converte os períodos para tipos numéricos.
        -- TRY_CAST evita interromper o pipeline quando um
        -- valor inválido precisa ser identificado posteriormente.
        try_cast(ano as integer) as ano,
        try_cast(trimestre as integer) as trimestre,

        -- Preserva a representação original da nota,
        -- permitindo distinguir ausência de valor inválido.
        nota as nota_original,

        -- Padroniza o separador decimal e converte a nota.
        -- Valores não numéricos serão classificados na validação.
        try_cast(
            replace(trim(nota), ',', '.') as double
        ) as nota,

        -- Preserva a proveniência para localizar o registro
        -- no arquivo de origem durante uma auditoria.
        arquivo,
        cast(linha as integer) as linha,
        origem

    from {{ source('bronze', 'notas') }}

),

validacao as (

    select

        n.*,
        t.serie,
        t.oferta,
        d.disciplina,
        d.area,

        case

            -- Um identificador de estudante vazio impede
            -- a identificação e o acompanhamento individual.
            when n.id_aluno is null
                or n.id_aluno = ''
                then 'ALUNO_INVALIDO'

            -- Restringe o cenário demonstrativo ao ano de 2026
            -- e aos três trimestres definidos no projeto.
            -- Períodos inválidos não devem integrar os indicadores.
            when n.ano is null
                or n.ano <> 2026
                or n.trimestre is null
                or n.trimestre not in (1, 2, 3)
                then 'PERIODO_INVALIDO'

            -- Impede que registros associados a turmas
            -- desconhecidas sejam utilizados nas agregações.
            when t.id_turma is null
                then 'TURMA_INVALIDA'

            -- Garante que a disciplina esteja cadastrada
            -- antes de utilizar suas informações analíticas.
            when d.id_disciplina is null
                then 'DISCIPLINA_INVALIDA'

            -- Ausência de avaliação não equivale a nota zero.
            -- O registro permanece identificado como não avaliado.
            when n.nota_original is null
                or trim(n.nota_original) = ''
                then 'NAO_AVALIADO'

            -- Rejeita textos não numéricos, valores não finitos
            -- e notas fora do domínio pedagógico de 0 a 10.
            -- Não são realizadas imputações ou correções arbitrárias.
            when n.nota is null
                or not isfinite(n.nota)
                or n.nota < 0
                or n.nota > 10
                then 'NOTA_INVALIDA'

            -- Registros que passaram pelas verificações anteriores
            -- são inicialmente classificados como válidos.
            else 'VALIDO'

        end as status_base

    from n

    -- LEFT JOIN preserva registros sem correspondência cadastral,
    -- permitindo classificá-los em vez de descartá-los silenciosamente.
    left join {{ ref('stg_turmas') }} t
        using (id_turma)

    left join {{ ref('stg_disciplinas') }} d
        using (id_disciplina)

),

conflitos as (

    select

        *,

        -- Identifica notas válidas diferentes para a mesma chave
        -- acadêmica. Havendo conflito, não existe evidência
        -- suficiente para escolher automaticamente uma nota.
        count(
            distinct case
                when status_base = 'VALIDO'
                then nota
            end
        ) over w as notas_distintas,

        -- Identifica associações a turmas distintas na mesma
        -- combinação de estudante, disciplina, ano e trimestre.
        count(distinct id_turma)
            over w as turmas_distintas,

        -- Ordenação determinística das ocorrências equivalentes
        -- após normalização, permitindo preservar a primeira
        -- e classificar as ocorrências excedentes como duplicadas.
        row_number() over (

            partition by

                id_aluno,
                id_disciplina,
                ano,
                trimestre,
                id_turma,
                status_base,
                nota

            order by arquivo, linha

        ) as ordem

    from validacao

    -- Define a chave acadêmica utilizada para avaliar conflitos
    -- entre registros referentes à mesma avaliação trimestral.
    window w as (

        partition by

            id_aluno,
            id_disciplina,
            ano,
            trimestre

    )

)

select

    *,

    case

        -- Preserva a classificação original dos registros
        -- que já apresentaram problemas de validade estrutural.
        when status_base not in ('VALIDO', 'NAO_AVALIADO')
            then status_base

        -- Conflitos possuem prioridade sobre duplicidades.
        -- Não se escolhe arbitrariamente entre notas ou turmas.
        when notas_distintas > 1
            or turmas_distintas > 1
            then 'CONFLITO'

        -- Ocorrências excedentes são classificadas para evitar
        -- contagem duplicada nos indicadores acadêmicos.
        when ordem > 1
            then 'DUPLICADO'

        -- Se existe uma nota válida para a mesma chave,
        -- o registro de ausência deixa de representar
        -- a situação atual da avaliação.
        when status_base = 'NAO_AVALIADO'
            and notas_distintas = 1
            then 'AUSENCIA_SUPERADA'

        -- Mantém os registros válidos e não avaliados
        -- que não apresentaram conflitos ou duplicidades.
        else status_base

    end as status

from conflitos
