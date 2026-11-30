select serie,trimestre,oferta,disciplina,avaliados,media,percentual_abaixo
from main.indicadores
order by percentual_abaixo desc nulls last, serie,trimestre,oferta,disciplina;
