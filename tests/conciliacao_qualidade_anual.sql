
-- ============================================================
-- EDUDATA 2.0
-- Teste de qualidade: conciliação dos indicadores anuais
-- ============================================================
--
-- OBJETIVO:
-- Garantir que todos os registros contabilizados na camada
-- Gold estejam distribuídos entre as classificações previstas.
--
-- REGRA DE GOVERNANÇA:
-- Total = válidos + não avaliados + quarentena.
--
-- Nenhuma quantidade pode ser negativa ou nula.
--
-- CRITÉRIO DE APROVAÇÃO:
-- A consulta deve retornar zero linhas.
-- Cada linha retornada representa uma inconsistência.
-- ============================================================

select
    ano,
    total,
    validos,
    ausentes,
    quarentena

from {{ ref('qualidade_anual') }}

where

    -- Identifica indicadores que não conciliam.
    total <> validos + ausentes + quarentena

    -- Identifica quantidades incompatíveis com contagens.
    or total < 0
    or validos < 0
    or ausentes < 0
    or quarentena < 0

    -- Identifica indicadores sem preenchimento.
    or total is null
    or validos is null
    or ausentes is null
    or quarentena is null
