-- Mantém rastreabilidade dos registros excluídos do consumo.
select * from {{ ref('notas_classificadas') }} where status not in ('VALIDO','NAO_AVALIADO')
