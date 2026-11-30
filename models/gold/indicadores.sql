-- Grão: uma linha por ano, trimestre, série, oferta e disciplina.
-- Referência pedagógica simulada de 6,0; ausentes não entram no denominador.
select ano,trimestre,serie,oferta,id_disciplina,disciplina,area,origem,
 concat_ws('|',ano,trimestre,serie,oferta,id_disciplina) as chave_indicador,
 count(nota) as avaliados, count(*) filter(where nota is null) as ausentes,
 avg(nota) as media, median(nota) as mediana, stddev_samp(nota) as desvio_padrao,
 count(*) filter(where nota<6) as abaixo_referencia,
 100.0*count(*) filter(where nota<6)/nullif(count(nota),0) as percentual_abaixo
from {{ ref('stg_notas') }}
group by ano,trimestre,serie,oferta,id_disciplina,disciplina,area,origem
