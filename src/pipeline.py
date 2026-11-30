"""Ingestão sem regras de negócio. Reconstrói Bronze e banco de trabalho."""
import csv,json,shutil
from pathlib import Path
import pyarrow as pa
from deltalake import write_deltalake,DeltaTable
import duckdb
from .gerar_dados import RAW,ROOT,gerar

def ler_csv(p):
    with p.open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def tabela(rows):
    return pa.Table.from_pylist(rows)

def main():
    gerar() if not RAW.exists() or not (RAW/'notas_1tri.csv').exists() else None
    bronze=ROOT/'data'/'bronze'; db=ROOT/'data'/'edudata.duckdb'
    if bronze.exists(): shutil.rmtree(bronze)
    if db.exists(): db.unlink()
    bronze.mkdir(parents=True)
    # Cópia byte a byte: preserva também a representação original dos arquivos.
    shutil.copytree(RAW,bronze/'arquivos')
    for tri in range(1,4):
        rows=ler_csv(RAW/f'notas_{tri}tri.csv')
        for i,r in enumerate(rows,2): r.update(arquivo=f'notas_{tri}tri.csv',linha=str(i),origem='SINTETICO')
        write_deltalake(str(bronze/'notas'),tabela(rows),mode='append')
    write_deltalake(str(bronze/'turmas'),tabela(json.loads((RAW/'turmas.json').read_text(encoding='utf-8'))))
    write_deltalake(str(bronze/'disciplinas'),tabela(ler_csv(RAW/'disciplinas.csv')))
    # Snapshot técnico para dbt: sem tratamento, sem filtros.
    with duckdb.connect(str(db)) as con:
        con.execute('create schema bronze')
        for nome in ['notas','turmas','disciplinas']:
            con.register('snapshot',DeltaTable(str(bronze/nome)).to_pyarrow_table())
            con.execute(f'create table bronze.{nome} as select * from snapshot'); con.unregister('snapshot')
    print('Bronze reconstruída; versões de notas:',DeltaTable(str(bronze/'notas')).version()+1)
if __name__=='__main__': main()
