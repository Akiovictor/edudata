-- Grão: trimestre e status de tratamento. Conciliação com Bronze.
select ano,trimestre,status,count(*) as registros
from {{ ref('notas_classificadas') }} group by all
