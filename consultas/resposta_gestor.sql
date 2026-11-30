
-- ============================================================
-- EDUDATA 2.0
-- Consulta gerencial: desempenho acadêmico
-- ============================================================
--
-- PERGUNTA DE NEGÓCIO:
-- Quais disciplinas e ofertas formativas apresentam os
-- maiores percentuais de estudantes abaixo da referência
-- pedagógica, considerando a série e o trimestre letivo?
--
-- FONTE:
-- Modelo indicadores da camada Gold.
--
-- DECISÕES DE GOVERNANÇA:
-- 1. Não consultar diretamente os dados brutos.
-- 2. Não recalcular indicadores nesta consulta.
-- 3. Não implementar regras de negócio na cláusula WHERE.
-- 4. Utilizar exclusivamente métricas previamente
--    calculadas e disponibilizadas pela camada Gold.
-- ============================================================

select

    -- Dimensões utilizadas nos recortes gerenciais.
    serie,
    trimestre,
    oferta,
    disciplina,

    -- Indicadores previamente calculados pelo dbt.
    avaliados,
    media,
    percentual_abaixo

from main.indicadores

-- Ordena os grupos pelo percentual abaixo da referência,
-- permitindo identificar aqueles que demandariam maior
-- atenção pedagógica no cenário demonstrativo.
--
-- NULLS LAST posiciona ao final os grupos sem percentual
-- calculável, evitando interpretá-los como prioritários
-- apenas pela ausência de informações.
--
-- Os critérios adicionais tornam a ordenação consistente
-- quando diferentes grupos apresentam o mesmo percentual.

order by
    percentual_abaixo desc nulls last,
    serie,
    trimestre,
    oferta,
    disciplina;
