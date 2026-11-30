
-- ============================================================
-- EDUDATA 2.0
-- Camada Gold: indicadores de qualidade dos dados
-- ============================================================
--
-- GRÃO:
-- Uma linha por ano, trimestre e status de tratamento.
--
-- OBJETIVO:
-- Monitorar a qualidade dos registros recebidos, permitindo
-- identificar a quantidade e a distribuição dos problemas
-- encontrados durante o processamento dos dados.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Preservar todas as classificações dos registros.
-- 2. Contabilizar separadamente registros válidos,
--    não avaliados, inválidos, duplicados e conflitantes.
-- 3. Permitir a conciliação das quantidades com a Bronze.
-- 4. Disponibilizar indicadores de qualidade previamente
--    calculados para consumo pelo dashboard.
-- ============================================================

select

    -- Dimensões temporais que permitem acompanhar
    -- a qualidade dos dados ao longo do ano letivo.
    ano,
    trimestre,

    -- Classificação atribuída na camada Silver conforme
    -- as regras de qualidade e governança documentadas.
    status,

    -- Contabiliza todos os registros de cada classificação.
    --
    -- COUNT(*) é utilizado em vez de COUNT(nota), pois
    -- registros com notas ausentes ou inválidas também
    -- precisam ser considerados no controle de qualidade.
    --
    -- Cada registro representa uma ocorrência recebida,
    -- e não necessariamente um estudante distinto.
    count(*) as registros

-- Utiliza a base completa de registros classificados,
-- incluindo aqueles destinados à quarentena.
--
-- A utilização de stg_notas excluiria registros
-- problemáticos e comprometeria a análise de qualidade
-- e a conciliação com os dados brutos.

from {{ ref('notas_classificadas') }}

-- Consolida as quantidades por ano, trimestre e status,
-- permitindo identificar padrões de inconsistência
-- e acompanhar a qualidade das informações recebidas.

group by all
