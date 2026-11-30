from deltalake import DeltaTable
import duckdb
from .gerar_dados import ROOT
if __name__=='__main__':
    path=str(ROOT/'data'/'bronze'/'notas'); atual=DeltaTable(path).version()
    with duckdb.connect() as con:
        for v in [atual-1,atual]:
            con.register('snapshot',DeltaTable(path,version=v).to_pyarrow_table())
            print('Versão',v,con.execute('select trimestre, count(*) as registros from snapshot group by trimestre order by trimestre').fetchall())
            con.unregister('snapshot')
