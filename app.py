"""EduData: visualização somente leitura de resultados previamente calculados."""
from pathlib import Path
import duckdb
import streamlit as st
import plotly.express as px

st.set_page_config(page_title='EduData', page_icon='📊', layout='wide')
DB = Path(__file__).resolve().parent / 'data' / 'edudata.duckdb'
st.title('EduData | Desempenho acadêmico')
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
    st.plotly_chart(fig, use_container_width=True)

try:
    if page == 'Visão geral':
        st.subheader(f'{disc} — {series}ª série, {tri}º trimestre')
        st.caption('Indicadores calculados pelo dbt. Referência pedagógica simulada: 6,0.')
        if sel.empty:
            st.warning('Sem registros para esta seleção.')
        else:
            chart(px.bar(sel, x='oferta', y='percentual_abaixo', color='oferta', range_y=[0,100], labels={'percentual_abaixo':'Notas abaixo da referência (%)','oferta':'Oferta formativa'}, text_auto='.1f'))
            chart(px.bar(sel, x='oferta', y='media', color='oferta', range_y=[0,10], labels={'media':'Nota média','oferta':'Oferta formativa'}, text_auto='.2f'))
        table(sel[['oferta','avaliados','ausentes','media','mediana','desvio_padrao','abaixo_referencia','percentual_abaixo']])
    elif page == 'Distribuição das notas':
        st.subheader('Distribuição das notas tratadas')
        st.caption('Boxplot descritivo dos registros Silver; não é usado para calcular a resposta gerencial.')
        df = read('select oferta, nota from main.stg_notas where ano=? and serie=? and disciplina=? and trimestre=? and nota is not null', [int(year),int(series),disc,tri])
        if not df.empty:
            fig = px.box(df, x='oferta', y='nota', color='oferta', points='all', range_y=[0,10]); fig.add_hline(y=6,line_dash='dash',annotation_text='Referência 6,0'); chart(fig)
        else: st.warning('Sem notas válidas.')
        table(sel[['oferta','avaliados','media','mediana','desvio_padrao']])
    elif page == 'Evolução trimestral':
        st.subheader('Evolução por oferta formativa')
        df = base[base.disciplina == disc].sort_values('trimestre')
        fig = px.line(df,x='trimestre',y='media',color='oferta',markers=True,range_y=[0,10]); fig.update_xaxes(dtick=1); chart(fig)
        fig = px.line(df,x='trimestre',y='percentual_abaixo',color='oferta',markers=True,range_y=[0,100]); fig.update_xaxes(dtick=1); chart(fig)
        st.caption('Médias por trimestre podem ter diferentes estudantes avaliados. A comparação pareada está na página Friedman.')
        table(df[['trimestre','oferta','avaliados','media','percentual_abaixo']])
    elif page in ['ANOVA de Welch','Games-Howell','Friedman']:
        names={'ANOVA de Welch':'gold_welch','Games-Howell':'gold_games_howell','Friedman':'gold_friedman'}
        sql=f'select * from main.{names[page]} where ano=? and serie=? and disciplina=?'
        params=[int(year),int(series),disc]
        if page != 'Friedman': sql+=' and trimestre=?'; params.append(tri)
        df=read(sql,params)
        st.subheader(page)
        if page=='ANOVA de Welch': st.caption('Comparação entre ofertas independentes. p_holm é o p-valor ajustado; significativo é a decisão previamente calculada.')
        elif page=='Games-Howell':
            st.caption('Comparações por pares. p_games_howell é ajustado dentro da família; significativo_exploratorio não implica confirmação quando o teste global não é significativo.')
            if not df.empty: chart(px.scatter(df,x='diferenca',y='grupo_a',color='grupo_b',hover_data=['p_games_howell','ic_inf','ic_sup'],labels={'diferenca':'Diferença média (A − B)','grupo_a':'Grupo A','grupo_b':'Grupo B'}))
        else: st.caption('Medidas repetidas dos mesmos estudantes com três notas válidas. n_pares identifica casos completos; kendall_w mede magnitude; p_holm é ajustado.')
        table(df)
    elif page=='Qualidade dos dados':
        st.subheader('Qualidade e quarentena')
        st.caption('Visão de todo o ano selecionado; não aplica filtros de série, disciplina ou trimestre.')
        df=read('select * from main.qualidade where ano=? order by trimestre,status',[int(year)])
        chart(px.bar(df,x='trimestre',y='registros',color='status',barmode='group')); table(df)
    else:
        st.subheader('Governança e linhagem')
        st.markdown('**Fluxo:** CSV/JSON → Python → Bronze (Delta Lake) → Silver (dbt) → Gold (dbt) → resultados estatísticos (Python) → painel.')
        st.markdown('**Documentação:** execute `dbt docs serve --profiles-dir .` em outro terminal e acesse [dbt Docs](http://localhost:8080).')
        st.code('python -m src.time_travel',language='powershell')
        p=Path(__file__).resolve().parent/'DECISOES.md'
        if p.exists(): st.markdown(p.read_text(encoding='utf-8'))
except duckdb.Error as exc:
    st.error(f'Falha ao consultar o banco: {exc}. Confira se dbt build e src.estatistica foram executados.')
