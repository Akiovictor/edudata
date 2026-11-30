# EduData 2.0 — Validação Técnica, Reprodutibilidade e Auditoria Estatística

**Autor:** Victor Akio Yanaguisawa
**Instituição:** Universidade Federal de Mato Grosso do Sul — UFMS
**Curso:** Residência em Engenharia de Software Inteligente
**Disciplina:** Gestão e Governança de Dados
**Projeto:** EduData 2.0 — novo trabalho acadêmico individual\
**Repositório:** https://github.com/Akiovictor/edudata

---

## 1. Objetivo

Este documento apresenta as evidências de validação técnica, operacional e matemática do EduData 2.0, desenvolvido como uma solução de engenharia e governança de dados aplicada à análise do desempenho acadêmico no Ensino Médio.

A validação foi organizada em cinco dimensões:

- Reprodutibilidade do ambiente computacional;
- Integridade e qualidade dos dados;
- Rastreabilidade e versionamento;
- Correção numérica das análises estatísticas;
- Funcionamento dos recursos analíticos e gerenciais.

O objetivo é demonstrar que o projeto pode ser reproduzido por terceiros a partir do repositório GitHub, sem necessidade de alterações manuais nos códigos ou arquivos de configuração, considerando um ambiente computacional compatível.

### 1.1. Escopo temporal das evidências

Este documento distingue duas etapas de validação:

- **Versão publicada anterior:** commit inicial `302d78c` e atualização `2b647a4`. O pipeline com oito modelos e 19 testes foi reproduzido em clone independente; a auditoria automatizada foi confirmada após a atualização do clone.
- **Versão revisada em 30/11/2026:** nove modelos e 25 testes, com documentação ampliada e ajustes no dashboard. Validada no projeto original e reconstruída em clone independente do commit publicado `7668ea5`, com evidências registradas na seção 10.7.

As seções 3 a 8 preservam as evidências históricas da versão anterior, salvo quando indicado expressamente. A seção 10 registra a execução da versão revisada.

## 2. Ambiente computacional

A validação foi realizada em sistema operacional Windows, utilizando Python e ambiente virtual independente.

### 2.1. Principais tecnologias

| Tecnologia | Versão | Finalidade |
|---|---|---|
| Python | 3.13.5 | Linguagem de programação |
| Git | 2.55.0 | Controle de versão do código |
| dbt-core | 1.9.11 | Transformação e documentação dos dados |
| dbt-duckdb | 1.9.6 | Integração entre dbt e DuckDB |
| DuckDB | 1.5.6 | Banco de dados analítico |
| Delta Lake | 1.7.0 | Armazenamento e versionamento dos dados |
| PyArrow | 22.0.0 | Manipulação de dados colunares |
| Pandas | 2.3.3 | Manipulação e análise de dados |
| NumPy | 2.5.5 | Computação numérica |
| SciPy | 1.18.1 | Métodos estatísticos |
| Streamlit | 1.67.0 | Interface gráfica |
| Plotly | 7.2.0 | Visualização interativa |

As dependências diretas estão registradas no arquivo `requirements.txt`.

O arquivo `requirements-lock.txt` registra adicionalmente as versões das dependências instaladas no ambiente original de desenvolvimento.

## 3. Validação da reprodutibilidade

### 3.1. Publicação do projeto

O projeto foi publicado em repositório público no GitHub:

https://github.com/Akiovictor/edudata

O commit inicial possui o identificador:

`302d78c`

Foram registrados inicialmente:

- 51 arquivos;
- 14.629 linhas adicionadas;
- Códigos-fonte em Python e SQL;
- Arquivos de configuração;
- Documentação técnica;
- Fontes de dados sintéticos;
- Arquivos Parquet;
- Histórico de transações do Delta Lake;
- Modelos e testes do dbt.

O ambiente virtual e o banco de dados DuckDB gerado localmente não foram incluídos no controle de versão, permitindo verificar a capacidade de reconstrução do sistema.

### 3.2. Execução em clone limpo

Para validar a reprodutibilidade, foi criada uma cópia independente do projeto diretamente a partir do GitHub.

Foram utilizadas duas estruturas distintas:

- Projeto original: `C:\Projetos\edudata`
- Ambiente de validação: `C:\Projetos\edudata_teste`

O procedimento compreendeu:

1. Clonagem do repositório público;
2. Criação de um novo ambiente virtual;
3. Instalação das dependências;
4. Verificação de conflitos entre bibliotecas;
5. Consulta ao histórico Delta Lake publicado;
6. Reconstrução do pipeline Python;
7. Execução dos modelos e testes do dbt;
8. Execução das análises estatísticas;
9. Validação do Time Travel reconstruído;
10. Execução da consulta gerencial;
11. Geração da documentação;
12. Visualização da DAG;
13. Inicialização do dashboard.

### 3.3. Comandos utilizados

**Clonagem do repositório:**

`git clone https://github.com/Akiovictor/edudata.git edudata_teste`

**Criação do ambiente virtual:**

`python -m venv .venv`

**Ativação do ambiente virtual no Windows:**

`.\.venv\Scripts\Activate.ps1`

**Instalação das dependências:**

`python -m pip install -r requirements.txt`

**Verificação das dependências:**

`python -m pip check`

Resultado:

`No broken requirements found.`

**Reconstrução do pipeline:**

`python -m src.pipeline`

Resultado:

`Bronze reconstruída; versões de notas: 3`

**Execução dos modelos e testes:**

`dbt build`

Resultado:

`PASS=27 WARN=0 ERROR=0 SKIP=0 TOTAL=27`

**Execução das análises estatísticas:**

`python -m src.estatistica`

**Consulta histórica:**

`python -m src.time_travel`

**Consulta gerencial:**

`python -m src.resposta`

**Geração da documentação:**

`dbt docs generate`

**Visualização da documentação:**

`dbt docs serve`

**Inicialização do dashboard:**

`python -m streamlit run app_v2.py`

### 3.4. Resultado da validação operacional

| Procedimento | Resultado |
|---|---|
| Clonagem do repositório | Aprovado |
| Criação de ambiente virtual independente | Aprovado |
| Instalação das dependências | Aprovado |
| Verificação de conflitos | Aprovado |
| Leitura do histórico Delta publicado | Aprovado |
| Reconstrução da camada Bronze | Aprovado |
| Construção das camadas Silver e Gold | Aprovado |
| Testes automatizados do dbt | Aprovado |
| Execução das análises estatísticas | Aprovado |
| Time Travel após reconstrução | Aprovado |
| Consulta gerencial | Aprovado |
| Geração da documentação | Aprovado |
| Visualização da DAG | Aprovado |
| Inicialização do dashboard | Aprovado |

Os procedimentos foram realizados sem alterações manuais nos códigos-fonte ou arquivos de configuração do repositório clonado.

A reprodutibilidade operacional foi demonstrada no ambiente Windows utilizado para a validação. A compatibilidade com outros sistemas operacionais não foi avaliada neste procedimento.

## 4. Validação da qualidade dos dados

### 4.1. Execução do dbt

A execução do comando `dbt build` apresentou os seguintes resultados:

| Indicador | Quantidade |
|---|---:|
| Fontes reconhecidas | 3 |
| Modelos Silver | 5 |
| Modelos Gold | 3 |
| Total de modelos | 8 |
| Testes automatizados | 19 |
| Operações aprovadas | 27 |
| Operações com erro | 0 |
| Operações ignoradas | 0 |

Resultado final:

`PASS=27 WARN=0 ERROR=0 SKIP=0 TOTAL=27`

O tempo de execução informado pelo dbt para a construção dos modelos e execução dos testes foi de 6,96 segundos no ambiente utilizado.

Esse tempo é apresentado como evidência da execução realizada, e não como garantia de desempenho em outros equipamentos.

### 4.2. Tipos de testes implementados

| Tipo de teste | Quantidade | Finalidade |
|---|---:|---|
| not_null | 8 | Verificar o preenchimento obrigatório |
| unique | 4 | Verificar a unicidade dos registros |
| accepted_values | 3 | Verificar valores pertencentes ao domínio permitido |
| relationships | 2 | Verificar integridade referencial |
| conciliacao | 1 | Verificar a conciliação dos registros |
| notas_limites | 1 | Verificar os limites válidos das notas |
| **Total** | **19** | |

Foram implementados 17 testes genéricos declarados no `schema.yml`, distribuídos em quatro categorias, além de dois testes personalizados em SQL.

Todos os testes foram aprovados na execução realizada.

### 4.3. Tratamento da qualidade dos dados

O pipeline contempla mecanismos para:

- Identificação de registros duplicados;
- Identificação de registros conflitantes;
- Verificação dos limites das notas;
- Verificação da integridade referencial;
- Identificação de valores ausentes;
- Separação de registros inválidos em quarentena;
- Preservação da rastreabilidade;
- Monitoramento de indicadores de qualidade;
- Conciliação entre registros processados e registros de origem.

A ausência de avaliação não é interpretada automaticamente como nota zero, evitando distorções nos indicadores de desempenho acadêmico.

## 5. Validação do versionamento e da rastreabilidade

### 5.1. Histórico Delta Lake

A camada Bronze utiliza Delta Lake para armazenamento e versionamento dos registros.

O histórico de notas possui três versões:

| Versão | Conteúdo | Registros acumulados |
|---|---|---:|
| 0 | Primeiro trimestre | 2.186 |
| 1 | Primeiro e segundo trimestres | 4.372 |
| 2 | Primeiro, segundo e terceiro trimestres | 6.558 |

Os valores correspondem aos registros brutos, anteriores à aplicação das regras de qualidade e transformação.

### 5.2. Time Travel

O recurso de Time Travel foi validado em dois momentos:

- Imediatamente após a clonagem do repositório, utilizando os arquivos Delta publicados no GitHub;
- Após a reconstrução da camada Bronze pelo pipeline Python.

Em ambos os procedimentos, foram reproduzidos os seguintes resultados:

**Versão 1:**

`[('1', 2186), ('2', 2186)]`

**Versão 2:**

`[('1', 2186), ('2', 2186), ('3', 2186)]`

A execução da mesma consulta sobre versões diferentes permite identificar a evolução histórica dos dados.

A validação demonstra que o histórico publicado pode ser consultado e que o pipeline consegue reconstruir um histórico funcional com as mesmas contagens por trimestre.

A equivalência das contagens não constitui, isoladamente, uma comparação integral de todos os valores ou arquivos binários entre os históricos.

### 5.3. Linhagem dos dados

A documentação e o grafo de dependências (Directed Acyclic Graph — DAG) foram gerados utilizando:

`dbt docs generate`

`dbt docs serve`

A visualização permitiu identificar as dependências entre as fontes e os modelos das camadas Silver e Gold.

A linhagem contribui para:

- Rastreabilidade das transformações;
- Identificação das dependências;
- Transparência das regras de processamento;
- Compreensão da origem dos indicadores;
- Análise de impacto de alterações nos modelos;
- Manutenção e auditoria do pipeline.

## 6. Validação matemática e estatística

### 6.1. Objetivo da auditoria

Além da validação operacional, foi realizada uma auditoria numérica das análises estatísticas implementadas no EduData 2.0.

O objetivo foi verificar a equivalência entre os resultados produzidos pelo sistema e implementações matemáticas alternativas ou funções estatísticas de referência.

Foram avaliados:

- ANOVA de Welch;
- Teste de comparações múltiplas de Games-Howell;
- Intervalos de confiança;
- Teste de Friedman;
- Coeficiente W de Kendall;
- Correção de Holm;
- Classificação dos resultados estatisticamente significativos.

### 6.2. Critérios de comparação

Foram adotadas as seguintes tolerâncias numéricas:

- Tolerância relativa: `rtol = 1e-9`;
- Tolerância absoluta: `atol = 1e-12`.

Diferenças numéricas dentro dessas tolerâncias foram consideradas aceitáveis, tendo em vista as limitações da representação computacional de números de ponto flutuante.

Os procedimentos utilizaram os dados reconstruídos no ambiente independente de validação.

### 6.3. ANOVA de Welch

A ANOVA de Welch foi utilizada para comparar o desempenho médio entre diferentes ofertas educacionais, considerando separadamente cada combinação de série, disciplina e trimestre.

A implementação do EduData foi comparada com a função de referência do SciPy:

`scipy.stats.f_oneway(*grupos, equal_var=False)`

Foram comparados:

- Estatística F;
- P-valor.

Resultados:

| Indicador | Resultado |
|---|---:|
| Testes comparados | 63 |
| Testes aprovados | 63 |
| Testes reprovados | 0 |
| Maior diferença na estatística F | 0,0 |
| Maior diferença nos p-valores | 1,6653345369377348e-16 |

A implementação apresentou equivalência numérica com a função de referência em todos os casos avaliados.

### 6.4. Games-Howell

O método de Games-Howell foi utilizado para realizar comparações entre pares de ofertas educacionais, sem exigir igualdade das variâncias entre os grupos.

Os resultados armazenados no DuckDB foram comparados com a função:

`scipy.stats.tukey_hsd(*grupos, equal_var=False)`

Foram avaliados:

- Diferenças entre médias;
- P-valores;
- Limites inferiores dos intervalos de confiança;
- Limites superiores dos intervalos de confiança.

Resultados:

| Indicador | Resultado |
|---|---:|
| Comparações realizadas | 462 |
| Comparações aprovadas | 462 |
| Comparações reprovadas | 0 |
| Maior diferença entre médias | 0,0 |
| Maior diferença nos p-valores | 2,220446049250313e-15 |
| Maior diferença no IC inferior | 1,3322676295501878e-14 |
| Maior diferença no IC superior | 1,3322676295501878e-14 |

Todos os resultados apresentaram equivalência numérica dentro das tolerâncias estabelecidas.

### 6.5. Teste de Friedman

O teste de Friedman foi utilizado para comparar o desempenho dos mesmos estudantes ao longo dos três trimestres.

A validação foi realizada por meio de uma implementação matemática alternativa, contemplando:

- Ordenação das observações em postos;
- Soma dos postos;
- Correção para empates;
- Cálculo da estatística qui-quadrado;
- Cálculo do p-valor;
- Verificação da quantidade de estudantes pareados.

A implementação de auditoria não utilizou diretamente a função `friedmanchisquare` para calcular a estatística de Friedman.

Resultados:

| Indicador | Resultado |
|---|---:|
| Testes comparados | 91 |
| Testes aprovados | 91 |
| Testes reprovados | 0 |
| Maior diferença na estatística qui-quadrado | 6,128431095930864e-14 |
| Maior diferença nos p-valores | 2,90878432451791e-14 |

Todos os resultados foram aprovados.

### 6.6. Coeficiente W de Kendall

O coeficiente W de Kendall foi utilizado como medida de tamanho de efeito associada ao teste de Friedman.

A validação considerou o cálculo independente:

W = Q / [n × (k − 1)]

Em que:

- Q representa a estatística do teste de Friedman;
- n representa o número de estudantes pareados;
- k representa o número de períodos avaliados.

Como o projeto considera três trimestres, k = 3.

Resultados:

| Indicador | Resultado |
|---|---:|
| Coeficientes avaliados | 91 |
| Coeficientes aprovados | 91 |
| Maior diferença numérica | 1,3322676295501878e-15 |

Também foi verificado que os coeficientes calculados permaneceram dentro do intervalo matemático esperado, entre 0 e 1.

### 6.7. Correção de Holm

A correção de Holm foi aplicada para controlar a ocorrência de falsos positivos decorrentes da realização de múltiplos testes estatísticos.

O ajuste foi realizado separadamente para duas famílias:

- 63 testes globais de Welch;
- 91 testes de Friedman.

A auditoria utilizou uma implementação alternativa da fórmula de ajuste, verificando:

- P-valores corrigidos;
- Classificação da significância estatística;
- Limites dos p-valores ajustados;
- Relação entre os p-valores originais e ajustados.

Resultados:

| Família de testes | Comparações | Aprovadas | Reprovadas | Maior diferença |
|---|---:|---:|---:|---:|
| Welch | 63 | 63 | 0 | 0,0 |
| Friedman | 91 | 91 | 0 | 0,0 |
| **Total** | **154** | **154** | **0** | **0,0** |

Todos os p-valores ajustados coincidiram numericamente com a implementação alternativa.

### 6.8. Validação da quantidade de resultados

A quantidade de análises produzidas também foi conferida considerando a estrutura dos dados sintéticos.

**ANOVA de Welch:**

3 séries × 7 disciplinas × 3 trimestres = 63 análises.

**Games-Howell:**

- Primeira série: 5 ofertas, correspondendo a 10 comparações entre pares;
- Segunda série: 4 ofertas, correspondendo a 6 comparações entre pares;
- Terceira série: 4 ofertas, correspondendo a 6 comparações entre pares.

Total:

(10 + 6 + 6) × 7 disciplinas × 3 trimestres = 462 comparações.

**Friedman:**

(5 + 4 + 4) × 7 disciplinas = 91 análises.

| Método | Quantidade esperada | Quantidade obtida |
|---|---:|---:|
| Welch | 63 | 63 |
| Games-Howell | 462 | 462 |
| Friedman | 91 | 91 |
| **Total** | **616** | **616** |

A correspondência demonstra a cobertura combinatória esperada para o conjunto de dados utilizado.

### 6.9. Resultado consolidado da auditoria estatística

| Procedimento | Verificações | Aprovadas | Reprovadas |
|---|---:|---:|---:|
| ANOVA de Welch | 63 | 63 | 0 |
| Games-Howell e intervalos de confiança | 462 | 462 | 0 |
| Friedman e W de Kendall | 91 | 91 | 0 |
| Holm aplicado a Welch | 63 | 63 | 0 |
| Holm aplicado a Friedman | 91 | 91 | 0 |
| **Total** | **770** | **770** | **0** |

Taxa de aprovação das verificações realizadas: **100%**.

O total de 770 corresponde a 616 análises estatísticas e 154 verificações adicionais dos ajustes de Holm. Não representa 770 hipóteses estatísticas independentes.

A auditoria demonstrou equivalência numérica para todos os casos avaliados, considerando os dados utilizados e as tolerâncias estabelecidas.

## 7. Validação da consulta gerencial

A consulta gerencial foi executada sobre a camada Gold, utilizando:

`python -m src.resposta`

O grupo identificado com a maior proporção de estudantes abaixo da referência analítica foi:

| Indicador | Resultado |
|---|---|
| Série | Terceira série |
| Trimestre | Primeiro |
| Oferta educacional | Regular — Ciências Humanas |
| Disciplina | Física |
| Estudantes avaliados | 24 |
| Estudantes abaixo da referência | 17 |
| Média das notas | 5,758333 |
| Percentual abaixo da referência | 70,833333% |

O percentual é obtido pela relação entre o número de estudantes avaliados com nota inferior a 6 e o total de estudantes avaliados no grupo.

Percentual = (17 / 24) × 100 = 70,83%.

O resultado foi reproduzido no ambiente independente, coincidindo com o resultado principal obtido no ambiente original de desenvolvimento.

A métrica permite demonstrar como um gestor educacional poderia identificar grupos prioritários para acompanhamento e planejamento de intervenções pedagógicas.

A nota 6 constitui uma referência analítica definida para o projeto, não uma afirmação sobre critérios oficiais de aprovação escolar.

## 8. Validação do dashboard EduData 2.0

O dashboard foi desenvolvido utilizando Streamlit e Plotly, com integração ao banco de dados DuckDB.

A interface contempla oito áreas de análise:

1. Visão geral dos indicadores;
2. Distribuição das notas por meio de boxplots;
3. Evolução do desempenho acadêmico;
4. ANOVA de Welch;
5. Comparações de Games-Howell;
6. Teste de Friedman;
7. Qualidade dos dados;
8. Governança e Time Travel.

A aplicação foi inicializada com sucesso no ambiente clonado, utilizando:

`python -m streamlit run app_v2.py`

A validação visual confirmou a abertura da interface, a apresentação dos indicadores iniciais, a disponibilização dos filtros e a geração dos gráficos da página inicial.

As oito áreas foram desenvolvidas e inspecionadas durante o desenvolvimento original. Posteriormente, as oito páginas também foram inspecionadas visualmente no clone atualizado no commit `2b647a4`, sem erros visíveis nas capturas apresentadas. Essa inspeção não equivale a um teste exaustivo de todos os filtros e exportações.

## 9. Limitações técnicas e metodológicas

### 9.1. Natureza sintética dos dados

O conjunto de dados utilizado no EduData 2.0 é sintético e foi elaborado para demonstrar a aplicação de técnicas de engenharia, governança e análise de dados em um contexto educacional.

Os resultados não representam evidências empíricas sobre estudantes, instituições ou ofertas educacionais reais.

### 9.2. Independência das observações

O desenho dos dados considera uma turma para cada combinação de série e oferta educacional.

Consequentemente, não é possível separar adequadamente o efeito da turma do efeito da oferta educacional.

Em aplicações reais, fatores como professores, condições socioeconômicas, características individuais e composição das turmas poderiam influenciar os resultados.

Os testes estatísticos não devem ser interpretados como demonstração de causalidade entre determinada oferta educacional e o desempenho acadêmico.

### 9.3. Tratamento dos dados ausentes

As análises de Welch e Games-Howell utilizam as observações válidas disponíveis em cada grupo.

O teste de Friedman considera somente os estudantes com notas disponíveis nos três trimestres.

Em aplicações reais, a exclusão de observações incompletas poderia produzir vieses caso a ausência de dados estivesse associada ao desempenho dos estudantes ou a outras características relevantes.

### 9.4. Comparações múltiplas

A correção de Holm foi aplicada separadamente às famílias de testes globais de Welch e Friedman.

O método de Games-Howell contempla o ajuste das comparações múltiplas dentro de cada família de ofertas educacionais.

Não foi aplicada uma correção global abrangendo conjuntamente todas as 462 comparações de Games-Howell. Por esse motivo, os resultados dessas comparações são classificados como exploratórios.

### 9.5. Aproximação estatística

O teste de Friedman utiliza a aproximação pela distribuição qui-quadrado para obtenção dos p-valores.

Considerando a existência de apenas três medidas repetidas, a interpretação inferencial deve ser realizada com cautela.

Métodos exatos ou baseados em permutação poderiam ser considerados em futuras evoluções do projeto.

### 9.6. Casos excepcionais

A implementação contempla verificações de quantidade mínima de observações e variâncias nulas.

Entretanto, situações excepcionais, como grupos constantes, resultados indefinidos e conjuntos de dados vazios, podem exigir tratamento adicional em uma aplicação de produção.

### 9.7. Avisos das bibliotecas

Durante a execução foram observados dois avisos técnicos:

- Aviso de descontinuação da versão 1.9.11 do dbt;
- Aviso de futura remoção do mecanismo PyArrow utilizado na conversão das tabelas Delta Lake.

Esses avisos não impediram a execução dos procedimentos avaliados.

Optou-se pela manutenção das versões utilizadas durante a validação, preservando a compatibilidade do ambiente computacional.

Uma futura atualização das dependências deverá ser acompanhada pela repetição dos testes de reprodutibilidade, qualidade e equivalência numérica.

### 9.8. Escopo da validação

A aprovação dos testes automatizados e a equivalência numérica das análises constituem evidências de correção computacional para os casos avaliados.

Esses resultados não eliminam a necessidade de avaliar:

- Adequação das hipóteses estatísticas;
- Representatividade dos dados;
- Validade externa;
- Qualidade das fontes em aplicações reais;
- Potenciais fatores de confusão;
- Segurança e privacidade em ambientes de produção;
- Desempenho com maiores volumes de dados.

A auditoria numérica demonstra equivalência computacional, mas não substitui a validação científica de uma aplicação empírica.

## 10. Validação da versão revisada — 30/11/2026

### 10.1. Alterações e motivação

A revisão foi orientada pelos requisitos da atividade individual de Gestão e Governança de Dados. Foram ampliados os comentários dos oito modelos originais, a documentação dos modelos no `schema.yml` e a descrição das decisões técnicas. A consulta gerencial continua selecionando e ordenando métricas prontas da Gold, sem recalculá-las.

Foi acrescentado o modelo `models/gold/qualidade_anual.sql`, com grão de uma linha por ano, dependente do modelo `qualidade`. Os totalizadores de registros recebidos, válidos, não avaliados e em quarentena passaram a ser calculados no dbt e consultados diretamente pelo `app_v2.py`. Essa mudança centraliza as regras de agregação na camada de consumo.

O dashboard também passou a usar uma escala contínua Viridis na matriz de p-valores Games-Howell. As classificações estatísticas continuam sendo recuperadas das tabelas persistidas. A linha de referência pedagógica no boxplot permanece um elemento visual, não um recálculo da métrica gerencial.

### 10.2. Construção dos modelos e testes

Comando executado no projeto original: `dbt build`.

| Indicador | Resultado |
|---|---:|
| Fontes | 3 |
| Modelos Silver | 5 |
| Modelos Gold | 4 |
| Modelos construídos | 9 |
| Testes not_null | 12 |
| Testes unique | 5 |
| Testes accepted_values | 3 |
| Testes relationships | 2 |
| Testes genéricos | 22 |
| Testes SQL personalizados | 3 |
| Testes aprovados | 25 |
| Operações aprovadas | 34 |
| Erros e etapas ignoradas | 0 |

Resultado registrado no terminal:

```text
Finished running 9 table models, 25 data tests in 0 hours 0 minutes and 3.05 seconds (3.05s).
Completed successfully
Done. PASS=34 WARN=0 ERROR=0 SKIP=0 TOTAL=34
```

O tempo de 3,05 segundos refere-se à execução informada pelo dbt, não ao tempo total de inicialização. O aviso de descontinuação do dbt 1.9.11 permanece, apesar de `WARN=0` no resumo das operações.

Os seis novos testes aprovados foram:

- `unique_qualidade_anual_ano`;
- `not_null_qualidade_anual_total`;
- `not_null_qualidade_anual_validos`;
- `not_null_qualidade_anual_ausentes`;
- `not_null_qualidade_anual_quarentena`;
- `conciliacao_qualidade_anual`.

O teste personalizado verifica a igualdade entre o total e a soma das três categorias, além da ausência de contagens negativas ou nulas. A conciliação com os registros brutos continua sendo verificada pelo teste `conciliacao` já existente. A consistência interna não é, isoladamente, uma validação independente de cada totalizador.

### 10.3. Indicadores anuais de qualidade

Valores observados na página de qualidade do dashboard atualizado:

| Classificação | Registros |
|---|---:|
| Total recebido | 6.558 |
| Válidos | 6.465 |
| Não avaliados | 69 |
| Quarentena | 24 |

Conciliação: 6.465 + 69 + 24 = 6.558.

O modelo agrega por ano, incluindo eventual grupo de ano nulo. A interface seleciona anos presentes nos indicadores acadêmicos; registros com ano inválido ou nulo podem exigir uma visualização adicional em futuras aplicações. Os totais apresentados referem-se ao cenário sintético de 2026.

### 10.4. Resposta gerencial revalidada

Comando: `python -m src.resposta`.

O primeiro resultado permaneceu Física, terceira série, oferta Regular — Ciências Humanas, primeiro trimestre, com 24 avaliados, média 5,758333 e percentual abaixo da referência de 70,833333% (17 de 24 estudantes). A consulta continua operando sobre `main.indicadores`.

### 10.5. Regeneração e auditoria estatística

Comando: `python -m src.estatistica`.

```text
gold_welch 63
gold_games_howell 462
gold_friedman 91
```

Em seguida, foi executado `python -m src.validar_estatistica`, com tolerância relativa de 1e-9, absoluta de 1e-12 e nível de significância de 0,05.

| Procedimento | Aprovadas | Reprovadas |
|---|---:|---:|
| Welch | 63 | 0 |
| Games-Howell | 462 | 0 |
| Friedman e W de Kendall | 91 | 0 |
| Holm — Welch | 63 | 0 |
| Holm — Friedman | 91 | 0 |
| **Total** | **770** | **0** |

| Grandeza | Maior erro absoluto registrado |
|---|---:|
| Welch — F | 4.4408920985006262e-16 |
| Welch — p | 2.3592239273284576e-16 |
| Games-Howell — diferença de médias | 0 |
| Games-Howell — p | 3.3306690738754696e-16 |
| Games-Howell — IC inferior | 1.1324274851176597e-14 |
| Games-Howell — IC superior | 1.1324274851176597e-14 |
| Friedman — qui-quadrado | 6.1284310959308641e-14 |
| Friedman — p | 2.9087843245179101e-14 |
| W de Kendall | 1.3322676295501878e-15 |
| Holm — Welch | 0 |
| Holm — Friedman | 0 |

```text
Total de verificacoes: 770
Total aprovado: 770
Total reprovado: 0
Taxa de aprovacao: 100.00%
Cobertura esperada: APROVADA

AUDITORIA APROVADA
```

A auditoria confirma a equivalência numérica nos casos avaliados. Não constitui comprovação de validade científica, causalidade ou representatividade dos dados sintéticos.

### 10.6. Dashboard e linhagem

O comando `python -m streamlit run app_v2.py` foi executado no projeto original. As páginas alteradas (Qualidade dos dados e Games-Howell) foram inspecionadas visualmente após a revisão, confirmando os quatro totalizadores anuais e a matriz Viridis, além da presença dos gráficos e tabelas correspondentes. Não foi realizada nova inspeção exaustiva das oito páginas nesta etapa.

O comando `dbt docs generate` reconheceu nove modelos, 25 testes e três fontes e gerou `target/catalog.json`. A DAG foi aberta por `dbt docs serve` e conferida visualmente, incluindo a dependência `notas_classificadas → qualidade → qualidade_anual` e o teste de conciliação anual. As tabelas estatísticas e o dashboard são externos à DAG do dbt.

### 10.7. Reconstrução independente da versão publicada

A versão revisada foi inicialmente testada no projeto original, utilizando a Bronze já existente. Posteriormente, o commit `7668ea5` foi publicado e clonado em `C:\Projetos\edudata_apresentacao`, com ambiente virtual próprio e instalação das dez dependências diretas a partir de `requirements.txt`. Não foram necessários ajustes manuais nos códigos ou arquivos de configuração para executar o pipeline.

| Procedimento | Evidência no novo clone |
|---|---|
| Identificação do commit | `7668ea5` (HEAD, main, origin/main) |
| Instalação das dependências | Concluída com sucesso |
| Time Travel antes da reconstrução | Versões 1 e 2 consultadas |
| `python -m src.pipeline` | Bronze reconstruída; três versões de notas |
| `dbt build --profiles-dir .` | 9 modelos, 25 testes, 34 operações aprovadas |
| Time Travel após reconstrução | Mesmas contagens por trimestre |
| `python -m src.resposta` | 70,833333%; Física, 3ª série, Regular — Ciências Humanas, 1º trimestre |
| `python -m src.estatistica` | 63 Welch, 462 Games-Howell, 91 Friedman |
| `python -m src.validar_estatistica` | 770/770 verificações aprovadas |
| `dbt docs generate --profiles-dir .` | Catálogo gerado; 9 modelos, 25 testes, 3 fontes e 473 macros |

Resultado do dbt no clone:

```text
Finished running 9 table models, 25 data tests in 0 hours 0 minutes and 9.95 seconds (9.95s).
Completed successfully
Done. PASS=34 WARN=0 ERROR=0 SKIP=0 TOTAL=34
```

O tempo acima refere-se à execução registrada pelo dbt, não ao tempo total de instalação ou inicialização. Permaneceram os avisos de descontinuação do dbt e do mecanismo PyArrow; eles não impediram as operações.

A mesma consulta histórica retornou, antes e após a reconstrução:

```text
Versão 1 [('1', 2186), ('2', 2186)]
Versão 2 [('1', 2186), ('2', 2186), ('3', 2186)]
```

A consulta gerencial reproduziu 24 estudantes avaliados, 17 abaixo da referência e média de 5,758333. A auditoria numérica reproduziu a cobertura esperada, com tolerância relativa de 1e-9, absoluta de 1e-12 e nível de significância de 0,05.

| Procedimento | Aprovadas | Reprovadas |
|---|---:|---:|
| Welch | 63 | 0 |
| Games-Howell | 462 | 0 |
| Friedman e W de Kendall | 91 | 0 |
| Holm — Welch | 63 | 0 |
| Holm — Friedman | 91 | 0 |
| **Total** | **770** | **0** |

| Grandeza | Maior erro absoluto no clone |
|---|---:|
| Welch — F | 0 |
| Welch — p | 2.2204460492503131e-16 |
| Games-Howell — diferença de médias | 0 |
| Games-Howell — p | 4.4408920985006262e-16 |
| Games-Howell — IC inferior | 4.4408920985006262e-16 |
| Games-Howell — IC superior | 4.4408920985006262e-16 |
| Friedman — qui-quadrado | 6.1284310959308641e-14 |
| Friedman — p | 2.9087843245179101e-14 |
| W de Kendall | 1.3322676295501878e-15 |
| Holm — Welch | 0 |
| Holm — Friedman | 0 |

Todas as verificações foram aprovadas. Os resultados demonstram reprodutibilidade operacional e equivalência numérica dentro das tolerâncias, não identidade binária dos artefatos nem validade empírica dos dados.

### 10.8. Verificações complementares sem evidência registrada

O retorno de `python -m pip check` e as inspeções visuais da DAG e do dashboard no clone `edudata_apresentacao` não foram apresentados para conferência. Portanto, essas verificações não são declaradas aprovadas nesta etapa. A geração do catálogo e as validações visuais no projeto original permanecem comprovadas, assim como as inspeções no clone anterior. A compatibilidade com outros sistemas operacionais não foi avaliada. O commit identificado acima é o código efetivamente validado; atualizações exclusivamente documentais posteriores não constituem nova execução do pipeline.

## 11. Síntese das evidências

| Dimensão | Evidência obtida |
|---|---|
| Reprodutibilidade | Clone anterior e clone do commit `7668ea5` aprovados quanto à reconstrução sem ajustes manuais |
| Engenharia de dados | Reconstrução das camadas Bronze, Silver e Gold |
| Qualidade dos dados | 19 testes aprovados no clone anterior; 25 na revisão local e no novo clone |
| Transformações | 8 modelos no clone anterior; 9 na revisão local e no novo clone |
| Execução do dbt | 27 operações no clone anterior; 34 na revisão local e no novo clone, sem erros |
| Versionamento | 3 versões Delta Lake |
| Rastreabilidade | DAG e documentação geradas |
| Time Travel | Consultas às versões históricas reproduzidas |
| Análises estatísticas | 616 resultados comparados numericamente |
| Correção de Holm | 154 verificações adicionais aprovadas |
| Auditoria numérica consolidada | 770 verificações aprovadas |
| Consulta gerencial | Resultado principal reproduzido |
| Dashboard | Oito páginas inspecionadas no clone anterior; duas páginas alteradas revalidadas no original; inspeção do novo clone não confirmada |
| Controle de versão | Repositório público no GitHub |

## 12. Conclusão

Os procedimentos de validação realizados demonstraram que o EduData 2.0 possui capacidade de reconstrução, rastreabilidade e execução em ambiente computacional independente.

A execução do pipeline Python e do dbt em clone limpo permitiu reconstruir as camadas Bronze, Silver e Gold sem necessidade de ajustes manuais nos códigos ou arquivos de configuração.

Na versão anterior foram construídos oito modelos e aprovados 19 testes, totalizando 27 operações bem-sucedidas no clone. Na revisão local de 30/11/2026 foram construídos nove modelos e aprovados 25 testes, totalizando 34 operações. A mesma reconstrução foi reproduzida no clone do commit `7668ea5`, com 34 operações aprovadas e 9,95 segundos de execução dos modelos e testes.

O histórico Delta Lake foi consultado antes e após a reconstrução do pipeline, demonstrando a capacidade de recuperação de estados históricos dos dados.

Adicionalmente, a auditoria matemática apresentou aprovação de 770 verificações numéricas relacionadas aos métodos estatísticos e à correção de múltiplos testes.

Os resultados evidenciam a integração entre engenharia de dados, governança, qualidade, documentação, rastreabilidade, reprodutibilidade e análise estatística.

Considerando o caráter sintético dos dados e as limitações metodológicas documentadas, o EduData 2.0 constitui uma demonstração funcional da aplicação dessas tecnologias ao contexto da gestão educacional.

---

**EduData 2.0 — Engenharia, Governança e Análise de Dados Educacionais.**