"""Testes inferenciais por série, disciplina e trimestre; dados sintéticos."""
import itertools
import numpy as np
import pandas as pd
from scipy.stats import f, studentized_range, friedmanchisquare
from .gerar_dados import ROOT

def welch(grupos):
    n=np.array([len(x) for x in grupos]); m=np.array([np.mean(x) for x in grupos]); s=np.array([np.var(x,ddof=1) for x in grupos]); k=len(n)
    if k<2 or min(n)<2 or min(s)<=0: return np.nan,np.nan,np.nan
    w=n/s; total=w.sum(); a=np.sum((1-w/total)**2/(n-1)); df2=(k*k-1)/(3*a)
    F=(np.sum(w*(m-np.sum(w*m)/total)**2)/(k-1))/(1+2*(k-2)*a/(k*k-1))
    return F,f.sf(F,k-1,df2),df2

def analisar(df):
    globais=[]; pares=[]; repetidas=[]
    for (ano,tri,serie,disc),dados in df.groupby(['ano','trimestre','serie','disciplina']):
        grupos={g:v.nota.dropna().to_numpy() for g,v in dados.groupby('oferta') if v.nota.notna().sum()>=2}
        if len(grupos)<2: continue
        F,p,df2=welch(list(grupos.values())); base=dict(ano=ano,trimestre=tri,serie=serie,disciplina=disc)
        globais.append(dict(**base,F=F,p=p,df2=df2,grupos=len(grupos)))
        for (a,x),(b,y) in itertools.combinations(grupos.items(),2):
            vx=np.var(x,ddof=1)/len(x); vy=np.var(y,ddof=1)/len(y); dif=np.mean(x)-np.mean(y)
            if vx+vy<=0: continue
            nu=(vx+vy)**2/(vx**2/(len(x)-1)+vy**2/(len(y)-1)); se=np.sqrt((vx+vy)/2)
            q=abs(dif)/se; pgh=studentized_range.sf(q,len(grupos),nu); limite=studentized_range.ppf(.95,len(grupos),nu)*se
            pares.append(dict(**base,grupo_a=a,grupo_b=b,n_a=len(x),n_b=len(y),diferenca=dif,p_games_howell=pgh,ic_inf=dif-limite,ic_sup=dif+limite))
    for (ano,serie,disc,oferta),dados in df.groupby(['ano','serie','disciplina','oferta']):
        p=dados.pivot(index='id_aluno',columns='trimestre',values='nota').reindex(columns=[1,2,3]).dropna()
        if len(p)<3: continue
        stat,pval=friedmanchisquare(p[1],p[2],p[3]); repetidas.append(dict(ano=ano,serie=serie,disciplina=disc,oferta=oferta,n_pares=len(p),chi2=stat,p=pval,kendall_w=stat/(len(p)*2)))
    g=pd.DataFrame(globais); h=pd.DataFrame(pares); r=pd.DataFrame(repetidas)
    # Holm global para os testes omnibus; GH já ajusta dentro de cada família de ofertas.
    for tab in [g,r]:
        tab['p_holm']=np.nan; valid=tab.p.dropna().sort_values(); m=len(valid)
        tab.loc[valid.index,'p_holm']=np.minimum(1,np.maximum.accumulate(valid.to_numpy()*np.arange(m,0,-1)))
        tab['significativo']=tab.p_holm<.05
    h=h.merge(g[['ano','trimestre','serie','disciplina','significativo']],on=['ano','trimestre','serie','disciplina'],how='left').rename(columns={'significativo':'omnibus_significativo'})
    h['significativo_exploratorio']=h.p_games_howell<.05
    return {'gold_welch':g,'gold_games_howell':h,'gold_friedman':r}

def main():
    import duckdb
    with duckdb.connect(str(ROOT/'data'/'edudata.duckdb')) as con:
        df=con.execute('select * from main.stg_notas').df()
        for nome,tab in analisar(df).items():
            con.register('resultado',tab); con.execute(f'create or replace table main.{nome} as select * from resultado'); con.unregister('resultado')
            print(nome,len(tab))
if __name__=='__main__': main()
