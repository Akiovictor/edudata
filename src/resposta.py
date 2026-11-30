import duckdb
from .gerar_dados import ROOT
if __name__=='__main__':
    with duckdb.connect(str(ROOT/'data'/'edudata.duckdb'),read_only=True) as con:
        print(con.execute((ROOT/'consultas'/'resposta_gestor.sql').read_text()).df().head(15).to_string(index=False))
