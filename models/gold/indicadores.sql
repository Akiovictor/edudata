
-- ============================================================
-- EDUDATA 2.0
-- Camada Gold: indicadores de desempenho acadêmico
-- ============================================================
--
-- GRÃO:
-- Uma linha por ano, trimestre, série, oferta e disciplina.
--
-- OBJETIVO:
-- Disponibilizar indicadores consolidados para identificar
-- grupos prioritários para acompanhamento pedagógico.
--
-- PERGUNTA DE NEGÓCIO:
-- Quais disciplinas e ofertas formativas apresentam os
-- maiores percentuais de estudantes abaixo da referência
-- pedagógica, considerando a série e o trimestre letivo?
--
-- DECISÕES DE GOVERNANÇA:
-- 1. A referência pedagógica simulada é de 6,0.
-- 2. Ausência de avaliação não equivale a nota zero.
-- 3. Somente notas válidas integram os cálculos de desempenho.
-- 4. As métricas são calculadas na camada Gold, evitando
--    regras de negócio na consulta final e no dashboard.
-- 5. O modelo utiliza uma tabela larga agregada para
--    facilitar o consumo dos indicadores pelos gestores.
-- ============================================================

select

    -- Dimensões temporais para acompanhamento do desempenho
    -- acadêmico ao longo dos períodos letivos.
    ano,
    trimestre,

    -- Dimensões acadêmicas utilizadas para comparar
    -- diferentes séries, ofertas e disciplinas.
    serie,
    oferta,
    id_disciplina,
    disciplina,
    area,

    -- Preserva a identificação da origem dos dados.
    origem,

    -- Chave composta correspondente ao grão declarado.
    -- Permite identificar unicamente cada grupo analítico
    -- e verificar sua unicidade nos testes do dbt.
    concat_ws(
        '|',
        ano,
        trimestre,
        serie,
        oferta,
        id_disciplina
    ) as chave_indicador,

    -- COUNT(nota) considera somente valores não nulos.
    -- Dessa forma, estudantes sem avaliação não integram
    -- o denominador dos indicadores de desempenho.
    count(nota) as avaliados,

    -- Contabiliza separadamente os registros sem avaliação,
    -- permitindo monitorar a cobertura das avaliações.
    count(*) filter (
        where nota is null
    ) as ausentes,

    -- A média representa o desempenho médio dos avaliados.
    -- Valores nulos são desconsiderados automaticamente.
    avg(nota) as media,

    -- A mediana complementa a média por ser menos sensível
    -- à influência de valores extremos.
    median(nota) as mediana,

    -- O desvio-padrão amostral caracteriza a dispersão
    -- das notas e complementa as medidas de tendência central.
    -- O resultado pode ser nulo quando houver menos de
    -- duas observações válidas.
    stddev_samp(nota) as desvio_padrao,

    -- Contabiliza os estudantes com notas inferiores
    -- à referência pedagógica simulada de 6,0.
    --
    -- Essa referência é demonstrativa e não representa
    -- necessariamente um critério oficial de aprovação.
    count(*) filter (
        where nota < 6
    ) as abaixo_referencia,

    -- MÉTRICA DERIVADA PRINCIPAL:
    --
    -- Percentual abaixo da referência =
    -- (quantidade abaixo de 6 / quantidade de avaliados) x 100
    --
    -- Essa métrica não existe pronta nas fontes originais.
    -- Seu cálculo permite comparar grupos com diferentes
    -- quantidades de estudantes avaliados.
    --
    -- NULLIF evita divisão por zero quando nenhum estudante
    -- possui nota válida.
    --
    -- Nesses casos, o percentual permanece nulo,
    -- pois não existe informação suficiente para calculá-lo.

    100.0 * count(*) filter (
        where nota < 6
    ) / nullif(
        count(nota),
        0
    ) as percentual_abaixo

-- Utiliza exclusivamente os registros previamente tratados
-- e classificados na camada Silver.
--
-- Os registros em quarentena não integram este modelo.

from {{ ref('stg_notas') }}

-- Consolida os registros individuais em grupos analíticos
-- utilizados para responder à pergunta de negócio.

group by

    ano,
    trimestre,
    serie,
    oferta,
    id_disciplina,
    disciplina,
    area,
    origem
