
-- ============================================================
-- EDUDATA 2.0
-- Camada Gold: indicadores anuais de qualidade dos dados
-- ============================================================
--
-- GRÃO:
-- Uma linha por ano.
--
-- OBJETIVO:
-- Disponibilizar indicadores consolidados de qualidade
-- para consumo direto pelo dashboard.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Centralizar os cálculos na camada Gold.
-- 2. Utilizar as classificações previamente produzidas
--    pela camada Silver.
-- 3. Evitar regras de cálculo de indicadores no dashboard.
-- 4. Preservar a possibilidade de conciliação dos registros.
-- ============================================================

select

    -- Dimensão temporal correspondente ao grão do modelo.
    ano,

    -- Total de registros recebidos e classificados.
    sum(registros) as total,

    -- Total de registros classificados como válidos.
    sum(
        case
            when status = 'VALIDO'
            then registros
            else 0
        end
    ) as validos,

    -- Total de registros classificados como não avaliados.
    -- Ausência de avaliação não equivale a nota zero.
    sum(
        case
            when status = 'NAO_AVALIADO'
            then registros
            else 0
        end
    ) as ausentes,

    -- Total de registros destinados à quarentena.
    -- Corresponde às classificações que não integram
    -- a base de notas tratadas da camada Silver.
    sum(
        case
            when status not in ('VALIDO', 'NAO_AVALIADO')
            then registros
            else 0
        end
    ) as quarentena

-- Utiliza os indicadores de qualidade já consolidados,
-- sem consultar diretamente os dados brutos.

from {{ ref('qualidade') }}

-- Consolidação anual dos indicadores de qualidade.
group by ano
