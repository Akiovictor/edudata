"""EduData: visualização somente leitura de resultados previamente calculados."""
from pathlib import Path
import duckdb
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

ORDEM = ["Regular - Ciências Humanas", "Regular - Ciências da Natureza", "Administração", "Desenvolvimento de Sistemas", "Inteligência Artificial e Dados"]
CORES = dict(zip(ORDEM, ["#2563eb", "#64748b", "#0d9488", "#d97706", "#9333ea"]))
ESTILO = dict(category_orders={"oferta": ORDEM}, color_discrete_map=CORES)

st.set_page_config(page_title='EduData', page_icon='📊', layout='wide')
DB = Path(__file__).resolve().parent / 'data' / 'edudata.duckdb'
st.title('EduData 2.0 | Desempenho acadêmico')
st.sidebar.title('EduData 2.0')
st.info('Dados integralmente sintéticos. Resultados demonstrativos, sem conclusões sobre estudantes reais.')

def read(sql, params=None):
    with duckdb.connect(str(DB), read_only=True) as con:
        return con.execute(sql, params or []).df()

if not DB.is_file():
    st.error('Banco não encontrado. Execute a ingestão, dbt build e src.estatistica antes de abrir o painel.')
    st.stop()
try:
    ind = read('select * from main.indicadores')
except duckdb.Error as exc:
    st.error(f'Não foi possível ler os indicadores: {exc}')
    st.stop()

page = st.sidebar.radio('Navegação', ['Visão geral','Distribuição das notas','Evolução trimestral','ANOVA de Welch','Games-Howell','Friedman','Qualidade dos dados','Governança'])
year = st.sidebar.selectbox('Ano', sorted(ind.ano.unique().tolist()))
series = st.sidebar.selectbox('Série', sorted(ind.serie.unique().tolist()))
base = ind[(ind.ano == year) & (ind.serie == series)]
disc = st.sidebar.selectbox('Disciplina', sorted(base.disciplina.unique().tolist()))
tri = st.sidebar.selectbox('Trimestre', [1,2,3], disabled=page in ['Evolução trimestral','Friedman','Qualidade dos dados','Governança'])
sel = base[(base.disciplina == disc) & (base.trimestre == tri)]

def table(df):
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button('Exportar tabela (CSV)', df.to_csv(index=False).encode('utf-8-sig'), 'edudata_resultados.csv', 'text/csv')

def chart(fig):
    fig.update_layout(template='plotly_white', margin=dict(l=20,r=20,t=55,b=35), legend_title_text='Oferta / categoria')
    st.plotly_chart(fig, use_container_width=True, config={'displaylogo':False,'toImageButtonOptions':{'format':'png','filename':'edudata_grafico','scale':2}})

try:
    if page == 'Visão geral':
        st.subheader(f'{disc} — {series}ª série, {tri}º trimestre')
        st.caption('Indicadores calculados pelo dbt. Referência pedagógica simulada: 6,0.')
        if sel.empty:
            st.warning('Sem registros para esta seleção.')
        else:
            chart(px.bar(sel, x='oferta', y='percentual_abaixo', color='oferta', **ESTILO, range_y=[0,100], labels={'percentual_abaixo':'Notas abaixo da referência (%)','oferta':'Oferta formativa'}, text_auto='.1f'))
            chart(px.bar(sel, x='oferta', y='media', color='oferta', **ESTILO, range_y=[0,10], labels={'media':'Nota média','oferta':'Oferta formativa'}, text_auto='.2f'))
        table(sel[['oferta','avaliados','ausentes','media','mediana','desvio_padrao','abaixo_referencia','percentual_abaixo']])
    elif page == 'Distribuição das notas':
        st.subheader('Distribuição das notas tratadas')
        st.caption('Boxplot descritivo dos registros Silver; não é usado para calcular a resposta gerencial.')
        df = read('select oferta, nota from main.stg_notas where ano=? and serie=? and disciplina=? and trimestre=? and nota is not null', [int(year),int(series),disc,tri])
        if not df.empty:
            fig = px.box(df, x='oferta', y='nota', color='oferta', **ESTILO, points='all', range_y=[0,11.5])
            fig.update_traces(boxmean=True)
            fig.add_hline(y=6,line_dash='dash',annotation_text='Referência 6,0')
            for row in sel.itertuples():
                fig.add_annotation(x=row.oferta,y=10.6,text=f'n={row.avaliados} | média={row.media:.2f}',showarrow=False,font=dict(size=11))
            chart(fig)
        else: st.warning('Sem notas válidas.')
        table(sel[['oferta','avaliados','media','mediana','desvio_padrao']])
    elif page == 'Evolução trimestral':
        st.subheader('Evolução por oferta formativa')
        df = base[base.disciplina == disc].sort_values('trimestre')
        fig = px.line(df,x='trimestre',y='media',color='oferta', **ESTILO,markers=True,range_y=[0,10]); fig.update_xaxes(dtick=1); chart(fig)
        fig = px.line(df,x='trimestre',y='percentual_abaixo',color='oferta', **ESTILO,markers=True,range_y=[0,100]); fig.update_xaxes(dtick=1); chart(fig)
        st.caption('Médias por trimestre podem ter diferentes estudantes avaliados. A comparação pareada está na página Friedman.')
        table(df[['trimestre','oferta','avaliados','media','percentual_abaixo']])
    elif page in ['ANOVA de Welch','Games-Howell','Friedman']:
        names={'ANOVA de Welch':'gold_welch','Games-Howell':'gold_games_howell','Friedman':'gold_friedman'}
        sql=f'select * from main.{names[page]} where ano=? and serie=? and disciplina=?'
        params=[int(year),int(series),disc]
        if page != 'Friedman': sql+=' and trimestre=?'; params.append(tri)
        df=read(sql,params)
        st.subheader(page)
        if page=='ANOVA de Welch':
            st.caption('Comparação entre ofertas independentes. Holm aplicado à família global de testes Welch executados; decisão a 5%.')
            if not df.empty:
                r=df.iloc[0]; a,b,c=st.columns(3)
                a.metric('Estatística F',f'{r.F:.4f}'); b.metric('p original',f'{r.p:.6g}'); c.metric('p ajustado (Holm)',f'{r.p_holm:.6g}')
                if pd.isna(r.p_holm): st.warning('Teste inconclusivo: resultado indisponível.')
                elif r.significativo: st.success('Diferença global detectada após ajuste de Holm.')
                else: st.info('Não foi detectada diferença global após ajuste de Holm. Isso não comprova igualdade.')
        elif page=='Games-Howell':
            st.caption('Comparações por pares. p_games_howell é ajustado dentro da família; significativo_exploratorio não implica confirmação quando o teste global não é significativo.')
            if not df.empty:
                df=df.copy(); df['comparacao']=df.grupo_a+' × '+df.grupo_b
                fig=go.Figure()
                for flag, grupo in df.groupby('significativo_exploratorio'):
                    fig.add_trace(go.Scatter(x=grupo.diferenca,y=grupo.comparacao,mode='markers',name='p GH < 0,05' if flag else 'p GH ≥ 0,05',marker=dict(color='#0d9488' if flag else '#64748b',size=9),error_x=dict(type='data',symmetric=False,array=(grupo.ic_sup-grupo.diferenca).clip(lower=0),arrayminus=(grupo.diferenca-grupo.ic_inf).clip(lower=0)),customdata=grupo[['p_games_howell','ic_inf','ic_sup']].to_numpy(),hovertemplate='%{y}<br>Diferença: %{x:.3f}<br>p: %{customdata[0]:.4g}<br>IC: [%{customdata[1]:.3f}, %{customdata[2]:.3f}]<extra></extra>'))
                fig.add_vline(x=0,line_dash='dash'); fig.update_layout(title='Diferenças médias e IC simultâneos de 95%',xaxis_title='Diferença média (A − B)',height=110+45*len(df)); chart(fig)
                grupos=[g for g in ORDEM if g in set(df.grupo_a)|set(df.grupo_b)]
                mat=pd.DataFrame(float('nan'),index=grupos,columns=grupos)
                for r in df.itertuples(): mat.loc[r.grupo_a,r.grupo_b]=mat.loc[r.grupo_b,r.grupo_a]=r.p_games_howell
                # Escala contínua para visualização dos p-valores.
                # A decisão de significância permanece nos resultados
                # estatísticos previamente calculados.
                fig = go.Figure(
                    go.Heatmap(
                        z=mat.values,
                        x=grupos,
                        y=grupos,
                        zmin=0,
                        zmax=1,
                        colorscale='Viridis',
                        colorbar=dict(title='p GH'),
                        text=mat.round(4).fillna('').astype(str).values,
                        texttemplate='%{text}',
                        hoverongaps=False
                    )
                )

                fig.update_layout(
                    title='Matriz de p-valores Games-Howell',
                    height=430
                )

                chart(fig)
                if not df.omnibus_significativo.all(): st.warning('Teste global não significativo após Holm: comparações por pares são exploratórias.')
        else:
            st.caption('Medidas repetidas dos mesmos estudantes com três notas válidas. Holm aplicado à família global de testes Friedman. W de Kendall: magnitude do efeito.')
            if not df.empty:
                chart(px.bar(df,x='oferta',y='kendall_w',color='oferta',**ESTILO,range_y=[0,1],text_auto='.3f',title='Magnitude do efeito (W de Kendall)'))
        table(df)
    elif page=='Qualidade dos dados':
        st.subheader('Qualidade e quarentena')
        st.caption('Visão de todo o ano selecionado; não aplica filtros de série, disciplina ou trimestre.')
        df=read('select * from main.qualidade where ano=? order by trimestre,status',[int(year)])
        a,b,c,d=st.columns(4)
        totais = read(
            "select total, validos, ausentes, quarentena "
            "from main.qualidade_anual where ano=?",
            [int(year)]
        ).iloc[0]
        a.metric('Registros recebidos', int(totais.total))
        b.metric('Válidos', int(totais.validos))
        c.metric('Não avaliados', int(totais.ausentes))
        d.metric('Quarentena', int(totais.quarentena))
        chart(px.bar(df,x='trimestre',y='registros',color='status',barmode='stack',title='Composição dos registros'))
        chart(px.bar(df[df.status!='VALIDO'],x='trimestre',y='registros',color='status',barmode='group',title='Detalhamento das ocorrências (sem válidos)'))
        table(df)
        st.subheader('Registros em quarentena')
        q=read('select * from main.quarentena where ano=?',[int(year)])
        st.dataframe(q,hide_index=True,use_container_width=True)
        st.download_button('Exportar quarentena',q.to_csv(index=False).encode('utf-8-sig'),'quarentena.csv','text/csv')
    else:
        st.subheader('Governança e linhagem')
        st.markdown('**Fluxo:** CSV/JSON → Python → Bronze (Delta Lake) → Silver (dbt) → Gold (dbt) → resultados estatísticos (Python) → painel.')
        st.markdown('**Documentação:** execute `dbt docs serve --profiles-dir .` em outro terminal e acesse [dbt Docs](http://localhost:8080).')
        st.markdown('**Fontes → Ingestão → Bronze → Silver → Gold → Painel**\n\nSilver → Quarentena | Silver → Estatística → Painel')
        st.subheader('Histórico Delta Lake')
        try:
            from deltalake import DeltaTable
            path=str(DB.parent/'bronze'/'notas'); delta=DeltaTable(path)
            st.dataframe(pd.DataFrame(delta.history()),hide_index=True)
            v=st.selectbox('Versão para consulta',list(range(delta.version()+1)),index=delta.version())
            with duckdb.connect() as con:
                con.register('snapshot',DeltaTable(path,version=v).to_pyarrow_table())
                st.dataframe(con.execute('select trimestre,count(*) registros from snapshot group by trimestre order by trimestre').df(),hide_index=True)
        except Exception as exc: st.warning(f'Histórico indisponível: {exc}')
        st.code('python -m src.time_travel',language='powershell')
        p=Path(__file__).resolve().parent/'DECISOES.md'
        if p.exists(): st.markdown(p.read_text(encoding='utf-8'))
except duckdb.Error as exc:
    st.error(f'Falha ao consultar o banco: {exc}. Confira se dbt build e src.estatistica foram executados.')
