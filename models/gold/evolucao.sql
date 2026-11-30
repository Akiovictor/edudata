
-- ============================================================
-- EDUDATA 2.0
-- Camada Gold: evolução longitudinal do desempenho acadêmico
-- ============================================================
--
-- GRÃO:
-- Uma linha por estudante, disciplina e ano letivo,
-- considerando a estabilidade da série e da oferta formativa
-- durante o período analisado.
--
-- OBJETIVO:
-- Acompanhar a evolução individual do desempenho acadêmico
-- ao longo dos três trimestres do ano letivo.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Comparar avaliações do mesmo estudante e disciplina.
-- 2. Não substituir notas ausentes por zero.
-- 3. Calcular a variação somente quando existem notas
--    válidas nos dois períodos comparados.
-- 4. Utilizar a referência pedagógica simulada de 6,0
--    para identificar a recuperação do desempenho.
-- ============================================================

with p as (

    select

        -- Identificadores que permitem acompanhar o mesmo
        -- estudante na mesma disciplina durante o ano letivo.
        id_aluno,
        id_disciplina,
        ano,

        -- Dimensões acadêmicas utilizadas nos recortes
        -- analíticos e nas comparações entre ofertas.
        serie,
        oferta,
        disciplina,

        -- Transforma os registros trimestrais em colunas,
        -- facilitando a comparação longitudinal das notas.
        --
        -- MAX é utilizado como função de agregação para
        -- realizar essa transformação.
        --
        -- A camada Silver garante a unicidade esperada
        -- dos registros por estudante, disciplina, ano
        -- e trimestre. Portanto, não se pretende selecionar
        -- a maior nota entre avaliações concorrentes.

        max(nota) filter (
            where trimestre = 1
        ) as nota_1,

        max(nota) filter (
            where trimestre = 2
        ) as nota_2,

        max(nota) filter (
            where trimestre = 3
        ) as nota_3

    -- Utiliza exclusivamente os registros tratados
    -- e classificados na camada Silver.
    --
    -- Notas ausentes permanecem nulas, evitando
    -- a criação artificial de informações acadêmicas.

    from {{ ref('stg_notas') }}

    -- Agrupa pelas dimensões não agregadas,
    -- consolidando os registros trimestrais do estudante.
    group by all

)

select

    *,

    -- Calcula a diferença entre as notas do terceiro
    -- e do primeiro trimestre.
    --
    -- Valor positivo: aumento da nota.
    -- Valor negativo: redução da nota.
    -- Valor igual a zero: manutenção da nota.
    --
    -- Quando uma das notas está ausente, o resultado
    -- permanece nulo, impedindo comparações indevidas.

    nota_3 - nota_1 as variacao_1_3,

    -- Indicador de recuperação do desempenho acadêmico.
    --
    -- Considera recuperação quando o estudante apresenta
    -- nota inferior a 6 no primeiro trimestre e nota
    -- igual ou superior a 6 no terceiro trimestre.
    --
    -- TRUE: recuperação identificada.
    -- FALSE: condição de recuperação não atendida.
    -- NULL: informações insuficientes para avaliação.
    --
    -- A referência de 6,0 possui finalidade demonstrativa
    -- e não representa necessariamente uma regra oficial
    -- de aprovação ou recuperação escolar.

    case
        when nota_1 is not null
            and nota_3 is not null
        then nota_1 < 6 and nota_3 >= 6
    end as recuperou

from p
