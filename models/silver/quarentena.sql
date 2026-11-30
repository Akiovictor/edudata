
-- ============================================================
-- EDUDATA 2.0
-- Camada Silver: quarentena de registros
-- ============================================================
--
-- GRÃO:
-- Uma linha por registro classificado e excluído da base
-- de notas tratadas.
--
-- OBJETIVO:
-- Preservar registros problemáticos para auditoria,
-- investigação e eventual correção na fonte.
--
-- DECISÃO DE GOVERNANÇA:
-- Os registros inválidos não são descartados definitivamente,
-- evitando perda de informação e permitindo rastreabilidade.
-- ============================================================

select
    *

from {{ ref('notas_classificadas') }}

-- Apenas registros válidos e não avaliados são admitidos
-- na base de notas tratadas.
--
-- As demais classificações permanecem na quarentena,
-- juntamente com os campos de proveniência e o motivo
-- da exclusão, sem comprometer os indicadores acadêmicos.

where status not in ('VALIDO', 'NAO_AVALIADO')
