# EduData 2.0 — Pipeline de Dados Educacionais

## 1. Apresentação

O EduData é um projeto de Engenharia e Governança de Dados aplicado à análise do desempenho acadêmico no Ensino Médio, desenvolvido como novo trabalho individual para a disciplina de Gestão e Governança de Dados da Residência em Engenharia de Software Inteligente da UFMS.

O projeto foi inspirado na pesquisa desenvolvida no IFPR, intitulada "Cultura digital e desempenho acadêmico no Ensino Médio: uma análise comparativa entre diferentes ofertas formativas".

Todos os dados individuais utilizados neste projeto são sintéticos, sem informações pessoais de estudantes reais.

## 2. Perguntas de negócio

### Pergunta principal

Quais ofertas formativas e disciplinas, dentro de cada série e trimestre, apresentam os maiores percentuais de estudantes com notas abaixo da referência pedagógica de 6,0?

### Perguntas complementares

- Como evolui o desempenho dos mesmos estudantes ao longo dos três trimestres?
- Existem diferenças estatisticamente significativas entre ofertas formativas comparáveis?
- Quais disciplinas apresentam maior necessidade de acompanhamento pedagógico?
- Qual é o impacto dos problemas de qualidade dos dados sobre o processamento das informações?

O percentual de estudantes com notas abaixo da referência constitui uma métrica derivada, inexistente nos arquivos originais: 100 × quantidade de notas inferiores a 6,0 / quantidade de estudantes avaliados. Ausências não integram o denominador; grupos sem avaliações recebem percentual nulo. O cálculo é realizado na Gold.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Ingestão, processamento e análises estatísticas |
| SQL | Transformações e consultas analíticas |
| dbt | Transformação, testes de qualidade e documentação |
| DuckDB | Banco de dados analítico |
| Delta Lake | Preservação, versionamento e Time Travel |
| PyArrow | Processamento de dados colunares |
| Pandas | Manipulação de dados |
| NumPy | Geração de dados e cálculos numéricos |
| SciPy | Testes estatísticos |
| Streamlit | Interface interativa |
| Plotly | Visualização dos resultados |
| Git e GitHub | Versionamento e distribuição do código-fonte |

## 4. Arquitetura

O projeto utiliza a arquitetura Medallion, composta pelas camadas Bronze, Silver e Gold.

Fluxo de processamento:

FONTES → INGESTÃO → BRONZE → SILVER → GOLD → RESPOSTA

| Camada | Responsabilidade |
|---|---|
| Fontes | Arquivos CSV e JSON |
| Ingestão | Captura e persistência dos dados sem regras de negócio |
| Bronze | Preservação dos dados brutos e histórico Delta Lake |
| Silver | Limpeza, tipagem, padronização e classificação |
| Gold | Indicadores acadêmicos, evolução e qualidade trimestral e anual previamente calculados |
| Consumo | Consultas SQL e dashboard interativo |

As análises estatísticas complementares são executadas em Python após o tratamento dos dados, com os resultados persistidos no DuckDB.

As decisões de arquitetura e governança estão detalhadas no arquivo DECISOES.md.

## 5. Características da base de dados

| Característica | Quantidade |
|---|---:|
| Estudantes sintéticos | 312 |
| Turmas | 13 |
| Séries do Ensino Médio | 3 |
| Ofertas formativas | 5 |
| Disciplinas | 7 |
| Trimestres | 3 |
| Registros brutos de notas | 6.558 |

### Ofertas formativas

- Ensino Médio Regular — Ciências Humanas.
- Ensino Médio Regular — Ciências da Natureza.
- Administração.
- Desenvolvimento de Sistemas.
- Inteligência Artificial e Dados.

A oferta de Inteligência Artificial e Dados está presente somente na primeira série, seguindo o desenho metodológico que inspirou o projeto.

### Fontes

A pasta data/raw contém:

- notas_1tri.csv
- notas_2tri.csv
- notas_3tri.csv
- disciplinas.csv
- turmas.json

Os dados podem ser regenerados utilizando o módulo src.gerar_dados, que utiliza semente aleatória fixa igual a 42.

Os arquivos contêm defeitos intencionais, incluindo:

- Notas ausentes.
- Notas fora dos limites permitidos.
- Textos não numéricos.
- Chaves desconhecidas.
- Diferenças nos separadores decimais.
- Espaços indevidos.
- Duplicidades.
- Registros conflitantes.

Esses defeitos permitem demonstrar a importância das regras de tratamento e dos testes de qualidade.

## 6. Estrutura do projeto

- data/raw: arquivos originais.
- data/bronze: arquivos preservados e tabelas Delta Lake.
- src: scripts Python.
- models: fontes e modelos SQL do dbt.
- tests: testes SQL personalizados.
- consultas: consultas analíticas.
- app.py: primeira versão do dashboard.
- app_v2.py: versão principal do dashboard.
- models/gold/qualidade_anual.sql: totalizadores anuais de qualidade.
- tests/conciliacao_qualidade_anual.sql: teste de consistência dos totalizadores.
- dbt_project.yml: configuração do projeto dbt.
- profiles.yml: configuração de conexão.
- requirements.txt: dependências diretas.
- requirements-lock.txt: registro do ambiente validado.
- DECISOES.md: decisões técnicas e de governança.
- README.md: documentação geral.
- VALIDACAO.md: evidências e histórico de validação.

## 7. Instalação e execução

### Ambiente validado

O projeto foi executado localmente no Windows, utilizando Python 3.13.5.

Versões principais utilizadas:

| Biblioteca | Versão |
|---|---|
| Python | 3.13.5 |
| dbt-core | 1.9.11 |
| dbt-duckdb | 1.9.6 |
| DuckDB | 1.5.6 |
| Delta Lake | 1.7.0 |
| PyArrow | 22.0.0 |
| Pandas | 2.3.3 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| Streamlit | 1.67.0 |
| Plotly | 7.2.0 |

### Etapa 1 — Criar o ambiente virtual

No Windows, utilizando o PowerShell:

```
python -m venv .venv
```

### Etapa 2 — Ativar o ambiente virtual

```
.\.venv\Scripts\Activate.ps1
```

Caso a política de execução do PowerShell impeça a ativação, utilizar:

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Etapa 3 — Instalar as dependências

```
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

### Etapa 4 — Executar a ingestão

```
python -m src.pipeline
```

Esse comando lê as fontes originais, preserva os dados brutos, constrói as tabelas Delta Lake e disponibiliza os dados para processamento pelo dbt.

### Etapa 5 — Executar as transformações e os testes

```
dbt build --profiles-dir .
```

Esse comando constrói os nove modelos SQL (cinco Silver e quatro Gold) e executa os 25 testes automatizados de qualidade.

### Etapa 6 — Executar as análises estatísticas

```
python -m src.estatistica
```

### Etapa 7 — Consultar o histórico Delta Lake

```
python -m src.time_travel
```

### Etapa 8 — Responder à pergunta de negócio

```
python -m src.resposta
```

### Etapa 9 — Gerar a documentação

```
dbt docs generate --profiles-dir .
```

### Etapa 10 — Visualizar a documentação e a DAG

```
dbt docs serve --profiles-dir .
```

A documentação estará disponível em:

http://localhost:8080

Para visualizar a DAG, clicar no botão de linhagem localizado no canto inferior direito da interface.

Pressionar Ctrl+C no terminal para encerrar o servidor.

### Etapa 11 — Executar o dashboard

```
python -m streamlit run app_v2.py
```

O dashboard estará disponível em:

http://localhost:8501

### Execução automatizada

O projeto também contém o módulo:

```
python -m src.executar_tudo
```

Esse módulo automatiza a sequência de processamento implementada no projeto original.

## 8. Versionamento dos dados

A camada Bronze utiliza Delta Lake para preservar os registros e permitir consultas a versões anteriores.

| Versão | Dados disponíveis | Registros acumulados |
|---|---|---:|
| 0 | Primeiro trimestre | 2.186 |
| 1 | Primeiro e segundo trimestres | 4.372 |
| 2 | Três trimestres | 6.558 |

O Time Travel permite executar a mesma consulta sobre diferentes versões da tabela.

Os arquivos Parquet e os respectivos diretórios _delta_log são mantidos na pasta data/bronze.

A reconstrução do pipeline elimina os artefatos derivados locais e recria as versões a partir das fontes originais. Portanto, não devem ser armazenados dados manuais nesses diretórios.

O banco DuckDB é reconstruível e não precisa ser versionado no Git.

## 9. Qualidade dos dados

O projeto utiliza 25 testes automatizados de qualidade, sendo 22 testes genéricos declarados no schema.yml e três testes SQL personalizados.

| Tipo de teste | Quantidade |
|---|---:|
| not_null | 12 |
| unique | 5 |
| accepted_values | 3 |
| relationships | 2 |
| Limites das notas | 1 |
| Conciliação dos registros | 1 |
| Conciliação da qualidade anual | 1 |
| Total | 25 |

Os testes verificam a integridade dos identificadores, duplicidades, valores permitidos, integridade referencial e limites das notas.

O teste de conciliação verifica se todos os registros brutos possuem um destino no processamento.

Os registros inválidos são encaminhados para quarentena, preservando informações de origem para auditoria.

O modelo `qualidade_anual` agrega a tabela `qualidade` por ano e disponibiliza os totais para o dashboard, sem recalculá-los na interface. O teste `conciliacao_qualidade_anual` verifica a igualdade entre o total e a soma das três categorias, além da ausência de valores negativos ou nulos.

| Classificação anual (2026) | Registros |
|---|---:|
| Válidos | 6.465 |
| Não avaliados | 69 |
| Quarentena | 24 |
| Total | 6.558 |

A conciliação interna dos totais não substitui o teste de conciliação com a Bronze. O painel filtra o ano selecionado; períodos inválidos ou nulos permanecem na base de qualidade, mas podem não aparecer nesse recorte.

## 10. Resultados da validação local

O pipeline foi executado com sucesso no ambiente Windows. Em 30/11/2026, os modelos revisados foram reconstruídos sobre a Bronze existente, com 25 testes aprovados e 3,05 segundos de execução dos modelos e testes. A versão publicada no commit `7668ea5` foi posteriormente reconstruída em clone independente, com nove modelos, 25 testes aprovados e 9,95 segundos de execução dos modelos e testes.

| Indicador | Resultado |
|---|---:|
| Modelos SQL executados | 9 |
| Testes de qualidade aprovados | 25 |
| Total de etapas aprovadas | 34 |
| Erros no dbt build | 0 |
| Avisos no resumo do dbt build | 0 |
| Etapas ignoradas | 0 |
| Versões Delta Lake | 3 |

Resultado do comando dbt build:

```
Completed successfully
PASS=34 WARN=0 ERROR=0 SKIP=0 TOTAL=34
```

A documentação atualizada do dbt foi gerada, e a DAG foi visualizada no navegador, incluindo `qualidade_anual` e `conciliacao_qualidade_anual`. O dbt emite aviso de descontinuação da versão 1.9.11, apesar de WARN=0 no resumo da execução. As dependências foram mantidas para preservar o ambiente validado.

O Time Travel foi executado com sucesso, permitindo recuperar os dados das versões 1 e 2 da tabela de notas.

Também foi possível consultar o histórico das três versões pela interface de governança do dashboard.

## 11. Resposta à pergunta de negócio

Na base sintética, o maior percentual de estudantes com notas abaixo da referência foi identificado em Física, na terceira série do Ensino Médio Regular com aprofundamento em Ciências Humanas, durante o primeiro trimestre.

| Indicador | Resultado |
|---|---:|
| Estudantes avaliados | 24 |
| Estudantes abaixo da referência | 17 |
| Nota média | 5,76 |
| Percentual abaixo da referência | 70,83% |

O indicador foi calculado na camada Gold e consultado por meio do arquivo consultas/resposta_gestor.sql.

Esse resultado exemplifica como dados acadêmicos tratados podem auxiliar na identificação de prioridades de acompanhamento pedagógico.

## 12. Análises estatísticas complementares

O projeto amplia a análise descritiva por meio de métodos estatísticos inferenciais.

| Método | Finalidade |
|---|---|
| ANOVA de Welch | Comparar médias entre ofertas formativas |
| Games-Howell | Identificar diferenças entre pares de ofertas |
| Friedman | Comparar medidas repetidas dos mesmos estudantes |
| W de Kendall | Avaliar a magnitude do efeito no teste de Friedman |
| Correção de Holm | Controlar comparações múltiplas nos testes globais |

Os resultados são armazenados em tabelas próprias.

| Tabela | Registros produzidos |
|---|---:|
| gold_welch | 63 |
| gold_games_howell | 462 |
| gold_friedman | 91 |
| Total | 616 |

As comparações entre ofertas são realizadas dentro da mesma série, disciplina e trimestre.

A análise longitudinal considera estudantes com três notas válidas.

Os resultados estatísticos são consultados por meio do arquivo consultas/estatistica.sql.

Essas análises são executadas posteriormente aos modelos dbt e não aparecem automaticamente na DAG do dbt.

## 13. Dashboard EduData 2.0

O projeto possui uma interface interativa desenvolvida com Streamlit e Plotly.

O dashboard disponibiliza oito páginas:

1. Visão geral.
2. Distribuição das notas.
3. Evolução trimestral.
4. ANOVA de Welch.
5. Games-Howell.
6. Friedman.
7. Qualidade dos dados.
8. Governança.

As funcionalidades incluem:

- Filtros por série, trimestre e disciplina.
- Indicadores de desempenho acadêmico.
- Boxplots.
- Gráficos de evolução trimestral.
- Resultados dos testes estatísticos.
- Intervalos de confiança.
- Matriz de p-valores com escala contínua Viridis, sem classificação adicional por limiar de significância.
- Gráficos de tamanho de efeito.
- Consulta aos registros em quarentena e totalizadores anuais provenientes da Gold.
- Histórico de versões Delta Lake.
- Exportação de tabelas e gráficos.

As regras de tratamento e os principais indicadores são calculados previamente nas etapas de processamento. A interface utiliza os dados tratados e os resultados persistidos para consulta e apresentação. Boxplots e contagens técnicas do Time Travel são visualizações complementares, não a resposta gerencial. A referência de 6,0 no gráfico é uma anotação visual fixa. As páginas Qualidade dos dados e Games-Howell foram revalidadas visualmente após as alterações; a inspeção das oito páginas ocorreu na versão anterior em clone independente.

## 14. Atendimento aos requisitos da atividade

| Requisito | Implementação |
|---|---|
| 1. Fontes | Cinco arquivos em dois formatos |
| 2. Ingestão | Python |
| 3. Preservação do bruto | Arquivos originais e Delta Lake |
| 4. Transformação | Modelos SQL do dbt |
| 5. Camada de consumo | Indicadores Gold |
| 6. Testes | 25 testes automatizados (22 genéricos e 3 personalizados) |
| 7. Linhagem | dbt Docs e DAG |
| 8. Resposta | Consulta SQL à camada Gold |
| 9. Versionamento | Três versões Delta Lake e Time Travel |

Os nove requisitos tiveram sua execução demonstrada no ambiente local. A reconstrução do pipeline, o dbt build, o Time Travel, a consulta gerencial, a auditoria estatística e a geração do catálogo foram também reproduzidos no clone do commit `7668ea5`. A inspeção visual da DAG e do dashboard nesse clone ainda não foi confirmada.

## 15. Roteiro de apresentação

Roteiro de referência de 20 minutos previsto no enunciado original. O formato e o prazo da nova avaliação individual devem ser confirmados com a docente. A demonstração deve usar um ambiente separado, com fontes preservadas e camadas derivadas inicialmente vazias.

### 0–4 minutos — Pergunta de negócio e fontes

- Contextualizar o projeto.
- Apresentar a pergunta de negócio.
- Demonstrar os arquivos originais.
- Mostrar os defeitos intencionais.

### 4–12 minutos — Demonstração do pipeline

- Executar python -m src.pipeline.
- Executar dbt build --profiles-dir .
- Apresentar as camadas Bronze, Silver e Gold.
- Demonstrar os testes de qualidade e a quarentena.

### 12–16 minutos — Linhagem e governança

- Apresentar a DAG.
- Executar python -m src.time_travel.
- Demonstrar a consulta em duas versões diferentes.
- Explicar as principais decisões documentadas no DECISOES.md.

### 16–20 minutos — Resultados

- Executar python -m src.resposta.
- Interpretar os indicadores acadêmicos.
- Apresentar as análises estatísticas complementares.
- Demonstrar o dashboard EduData 2.0.

## 16. Reprodutibilidade

As dependências diretas são registradas no requirements.txt.

O arquivo requirements-lock.txt registra as versões completas das bibliotecas do ambiente local validado.

Os arquivos originais e o histórico Delta Lake devem integrar o repositório Git.

O ambiente virtual, o banco DuckDB, os logs e os arquivos temporários são reconstruíveis e não precisam integrar o repositório.

A versão publicada no commit `2b647a4` foi reproduzida em clone independente no Windows, sem ajustes manuais nos dados ou no código. O procedimento foi repetido com sucesso no commit `7668ea5`, em novo ambiente virtual, com `python -m src.pipeline` e `dbt build --profiles-dir .`, sem ajustes manuais nos códigos ou arquivos de configuração.

## 17. Verificações complementares pendentes

- Registrar o retorno de `python -m pip check` no clone do commit `7668ea5`.
- Confirmar visualmente a DAG e o dashboard nesse novo clone; o catálogo dbt já foi gerado e as páginas alteradas foram inspecionadas no ambiente original.
- Verificar compatibilidade com outros ambientes computacionais, ainda não demonstrada.

## 18. Limitações e ética

Todos os registros individuais utilizados são sintéticos.

O projeto é inspirado no desenho metodológico da pesquisa do IFPR, mas não constitui uma reprodução empírica dos resultados do TCC.

A referência de 6,0 é demonstrativa e não representa um critério oficial de aprovação escolar.

As diferenças observadas entre ofertas formativas não demonstram relações causais.

A existência de uma única turma por oferta e série não permite separar o efeito da turma do efeito da oferta formativa.

Uma eventual utilização com dados reais dependerá de autorização institucional, proteção das informações, validação das regras pedagógicas e revisão das limitações metodológicas.

Para informações adicionais sobre as decisões técnicas e metodológicas, consultar o arquivo DECISOES.md.

## 19. Validação técnica e auditoria estatística

A versão anterior (commit `2b647a4`) foi validada em clone limpo com oito modelos e 19 testes. A revisão atual, com nove modelos e 25 testes, foi validada no ambiente original em 30/11/2026. Os resultados abaixo correspondem à revisão atual, reproduzida também em clone independente do commit `7668ea5`.

### Resultados da validação

| Indicador | Resultado |
|---|---:|
| Modelos dbt construídos | 9 |
| Testes automatizados de qualidade aprovados | 25 |
| Operações dbt bem-sucedidas | 34/34 |
| Versões Delta Lake | 3 |
| Análises estatísticas | 616 |
| Verificações adicionais da correção de Holm | 154 |
| Total de verificações numéricas aprovadas | 770/770 |
| Taxa de aprovação da auditoria numérica | 100% |

Na revisão atual, tanto no ambiente original quanto no novo clone, a auditoria aprovou 770/770 verificações com tolerância relativa de 1e-9 e absoluta de 1e-12. O maior erro absoluto observado foi de aproximadamente 6,13e-14 (Friedman).

### Executar a auditoria estatística

Após a reconstrução do pipeline, a execução do dbt e a geração das tabelas estatísticas, execute:

`python -m src.validar_estatistica`

O script realiza comparações com implementações estatísticas de referência e formulações matemáticas alternativas, contemplando:

- ANOVA de Welch;
- Games-Howell;
- Intervalos de confiança;
- Teste de Friedman;
- Coeficiente W de Kendall;
- Correção de Holm.

A auditoria utiliza o banco de dados em modo somente leitura e retorna código de saída diferente de zero em caso de reprovação.

### Documentação complementar

- [DECISOES.md](DECISOES.md): decisões arquiteturais, técnicas e metodológicas.
- [VALIDACAO.md](VALIDACAO.md): evidências de reprodutibilidade, qualidade dos dados, auditoria estatística e limitações.

A equivalência numérica foi demonstrada para o conjunto de dados sintéticos utilizado, não constituindo validação empírica ou comprovação de relações causais.
