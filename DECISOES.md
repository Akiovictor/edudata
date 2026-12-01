# Decisões de governança — EduData 2.0

## 1. Contextualização e pergunta de negócio

O EduData é um projeto de engenharia e governança de dados aplicado à análise do desempenho acadêmico no Ensino Médio, inspirado em uma pesquisa desenvolvida no IFPR sobre a comparação entre diferentes ofertas formativas.

O EduData 2.0 foi desenvolvido como um novo projeto acadêmico individual para a disciplina de Gestão e Governança de Dados da Residência em Engenharia de Software Inteligente da UFMS. Possui pergunta de negócio, fontes sintéticas e implementação próprias.

O projeto busca responder à seguinte pergunta de negócio:

**Quais disciplinas e ofertas formativas apresentam os maiores percentuais de estudantes com notas abaixo da referência pedagógica, considerando a série e o trimestre letivo?**

Complementarmente, são analisadas a evolução trimestral do desempenho e as diferenças estatísticas entre as ofertas formativas.

O percentual de estudantes abaixo da referência constitui uma métrica derivada, inexistente nas fontes originais, calculada na camada Gold (`models/gold/indicadores.sql`). A métrica corresponde a 100 × número de estudantes avaliados com nota inferior a 6,0 / número de estudantes avaliados no grupo. A ausência de avaliação não integra esse denominador.

## 2. Decisão 1 — Arquitetura de armazenamento

### Arquitetura escolhida

Foi adotada a arquitetura Medallion, composta pelas camadas Bronze, Silver e Gold.

| Camada | Tecnologia | Responsabilidade |
|---|---|---|
| Bronze | Python e Delta Lake | Preservação e versionamento dos dados brutos |
| Silver | dbt e SQL | Limpeza, tipagem, padronização e classificação |
| Gold | dbt, SQL e DuckDB | Materialização de indicadores acadêmicos |

A camada Bronze preserva os arquivos CSV e JSON byte a byte, além de armazenar tabelas Delta com campos textuais e informações de proveniência.

A camada Silver aplica as regras de tratamento, identifica registros inválidos e produz uma base adequada para análise.

A camada Gold disponibiliza indicadores previamente calculados para consultas SQL e visualizações. A versão atual contém cinco modelos Silver e quatro Gold, incluindo `qualidade_anual`, que centraliza os totalizadores de qualidade para consumo direto.

### Justificativa

A separação em camadas permite distinguir os dados recebidos das informações tratadas e dos resultados disponibilizados aos gestores.

O Delta Lake foi escolhido para preservar o histórico das versões e permitir consultas retrospectivas por meio de Time Travel.

O DuckDB foi escolhido por permitir processamento analítico local, sem necessidade de infraestrutura de servidores ou serviços externos.

Um snapshot técnico das tabelas Delta é carregado no esquema Bronze do DuckDB sem aplicação de regras de negócio, permitindo que o dbt realize as transformações diretamente em SQL.

A solução evita a necessidade de Apache Spark e extensões remotas.

O pipeline foi desenvolvido como uma prova de conceito reproduzível. A reconstrução remove somente os artefatos derivados locais e recria três commits Delta a partir dos arquivos de entrada. Não se trata de um sistema incremental de produção.

### Evidências da implementação

- `src/pipeline.py`: ingestão, preservação e reconstrução dos artefatos derivados.
- `data/raw/`: fontes originais sintéticas.
- `data/bronze/`: arquivos preservados e tabelas Delta versionadas.
- `models/silver/`: transformações e classificação dos registros.
- `models/gold/`: modelos de consumo.
- `profiles.yml` e `dbt_project.yml`: configuração do ambiente analítico.

### Versionamento

- Versão 0: registros do primeiro trimestre.
- Versão 1: registros do primeiro e segundo trimestres.
- Versão 2: registros dos três trimestres.

Essa estratégia permite recuperar os dados disponíveis em diferentes momentos do ano letivo.

## 3. Decisão 2 — Grão dos dados e modelagem

O grão define o significado de cada linha de uma tabela.

| Modelo | Grão |
|---|---|
| Silver — notas | Estudante × disciplina × ano × trimestre |
| Gold — indicadores | Ano × trimestre × série × oferta × disciplina |
| Gold — evolução | Estudante × disciplina × ano, sob estabilidade da série e oferta |
| Gold — qualidade | Ano × trimestre × status de tratamento |
| Gold — qualidade anual | Ano |
| ANOVA de Welch | Ano × série × disciplina × trimestre |
| Games-Howell | Ano × série × disciplina × trimestre × par de ofertas |
| Friedman | Ano × série × disciplina × oferta |

Na tabela Gold de indicadores, uma linha representa, por exemplo, o desempenho dos estudantes da primeira série de Desenvolvimento de Sistemas, em Matemática, no primeiro trimestre de 2026.

A turma permanece disponível na camada Silver, mas não integra o grão da tabela principal de indicadores. Portanto, os resultados principais não distinguem diferentes turmas pertencentes à mesma oferta e série.

A agregação facilita a identificação de grupos prioritários, mas não permite identificar estudantes individuais nem distinguir turmas da mesma oferta e série diretamente na tabela Gold de indicadores. Para investigações detalhadas, utiliza-se a camada Silver.

A tabela de evolução pressupõe estabilidade da oferta formativa do estudante durante o período analisado.

### Justificativa da tabela larga

Optou-se por uma tabela larga agregada na camada de consumo em vez de um modelo dimensional em estrela.

Essa escolha foi motivada pelo volume reduzido de dados, pelo conjunto delimitado de perguntas de negócio e pela necessidade de facilitar a consulta por gestores educacionais.

Os indicadores, as dimensões de análise e as informações necessárias à interpretação encontram-se previamente consolidados, evitando a implementação de regras de negócio nas consultas finais ou no dashboard.

Uma arquitetura dimensional em estrela poderá ser considerada futuramente, caso o projeto seja ampliado para múltiplas instituições, anos letivos ou novos conjuntos de indicadores.

## 4. Decisão 3 — Tratamento de dados ambíguos

O principal problema de ambiguidade identificado é a interpretação de uma nota ausente.

Uma nota vazia pode representar uma avaliação ainda não realizada, um lançamento pendente ou uma informação desconhecida. Não existe evidência suficiente para classificá-la automaticamente como nota zero.

### Regra adotada

- Nota vazia: classificada como NAO_AVALIADO.
- Nota zero válida: mantida como zero.
- Notas ausentes são excluídas do denominador de estudantes avaliados.
- Registros não avaliados são contabilizados separadamente.

### Impacto sobre os indicadores

Considere quatro estudantes com os seguintes registros: 8,0; 6,0; 7,0 e uma nota ausente.

Caso a ausência fosse interpretada como zero, a média seria 5,25.

Caso a ausência seja interpretada como estudante ainda não avaliado, a média dos estudantes avaliados será 7,00.

No primeiro cenário, o percentual de estudantes abaixo de 6,0 seria 25% (1/4); no segundo, seria 0% (0/3). A interpretação inadequada introduziria uma diferença artificial de 25 pontos percentuais no indicador gerencial.

A escolha inadequada poderia produzir uma interpretação equivocada do desempenho acadêmico e direcionar incorretamente uma intervenção pedagógica.

### Responsabilidade pela decisão

A interpretação institucional deverá ser validada pela coordenação pedagógica e pela secretaria escolar, responsáveis pelos procedimentos de avaliação e lançamento das notas.

Em uma aplicação institucional, a implementação técnica caberia aos responsáveis pela engenharia de dados, após aprovação da regra pela área de negócio. Nesta prova de conceito individual, a regra foi adotada pelo autor como hipótese demonstrativa, sem pretensão de estabelecer uma política institucional.

A referência de 6,0 utilizada no projeto constitui um parâmetro demonstrativo de acompanhamento pedagógico, não uma regra oficial de aprovação escolar.

## 5. Decisão 4 — Destino dos registros inválidos

Optou-se pela preservação dos registros inválidos em uma tabela de quarentena, em vez de sua exclusão definitiva.

| Problema identificado | Exemplo | Tratamento |
|---|---|---|
| Nota fora do intervalo de 0 a 10 | 12 ou -1 | Quarentena |
| Texto não numérico inválido | sete | Quarentena |
| Turma desconhecida | T99 | Quarentena |
| Disciplina desconhecida | D99 | Quarentena |
| Separador decimal inconsistente | 7,5 | Padronização |
| Identificador não padronizado | t11 com espaços | Padronização |
| Duplicatas excedentes | 5.1 e 5.1 | Manter um registro e quarentenar o excedente |
| Notas válidas conflitantes | 5.3 e 0.0 | Quarentena de ambos os registros |
| Ausência de nota | Campo vazio | Classificação NAO_AVALIADO |

Quando existem duplicatas exatas após a normalização, mantém-se a primeira ocorrência e registram-se as ocorrências excedentes na quarentena.

Os registros inválidos preservam as informações de origem e linha, permitindo auditoria e investigação.

### Justificativa

O descarte definitivo impediria a identificação posterior das causas das inconsistências.

A substituição indiscriminada dos valores inválidos por zero ou por uma média introduziria informações artificiais e poderia alterar os resultados acadêmicos.

A quarentena permite preservar os registros problemáticos sem comprometer os indicadores disponibilizados na camada Gold.

A camada Bronze nunca é corrigida diretamente.

O teste de conciliação verifica se todos os registros brutos possuem um destino no processo de tratamento, evitando perdas silenciosas de informações.

### Evidências quantitativas

| Classificação consolidada | Registros |
|---|---:|
| Recebidos | 6.558 |
| Válidos | 6.465 |
| Não avaliados | 69 |
| Quarentena | 24 |

Os 24 registros em quarentena foram confirmados no painel atualizado e correspondem à diferença entre o total recebido e os registros válidos ou não avaliados (6.558 = 6.465 + 69 + 24). A distribuição detalhada por motivo pode ser consultada no modelo de qualidade. A classificação é implementada nos modelos `models/silver/notas_classificadas.sql`, `models/silver/stg_notas.sql` e `models/silver/quarentena.sql`; o teste `tests/conciliacao.sql` verifica a conciliação dos registros.

## 6. Qualidade dos dados

O projeto utiliza testes automatizados do dbt para verificar:

- Integridade dos identificadores;
- Ausência de duplicidades nas chaves tratadas;
- Valores permitidos;
- Integridade referencial;
- Limites válidos das notas;
- Conciliação entre os registros recebidos e processados.

A versão anterior foi reproduzida em clone limpo do GitHub, com oito modelos e 19 testes aprovados, sem alterações manuais de código ou configuração.

Na versão atual, a execução local de 30/11/2026 construiu nove modelos e aprovou todos os 25 testes, incluindo os seis acrescentados ao modelo `qualidade_anual`.

| Tipo de teste | Quantidade |
|---|---:|
| `not_null` | 12 |
| `unique` | 5 |
| `accepted_values` | 3 |
| `relationships` | 2 |
| SQL personalizados | 3 |
| Total | 25 |

O arquivo `models/schema.yml` contém os 22 testes genéricos. Os arquivos `tests/conciliacao.sql`, `tests/notas_limites.sql` e `tests/conciliacao_qualidade_anual.sql` complementam a cobertura. O último verifica a consistência interna dos totais anuais, incluindo valores nulos ou negativos; não substitui a conciliação com a Bronze.

Resultado do `dbt build` da versão atual: `PASS=34 WARN=0 ERROR=0 SKIP=0 TOTAL=34`. O catálogo dbt foi regenerado e a DAG atualizada foi inspecionada visualmente.

A reconstrução independente desta revisão foi confirmada no commit `7668ea5`, com nove modelos, 25 testes e 34 operações aprovadas, sem erros ou etapas ignoradas. O catálogo foi gerado no novo clone; sua inspeção visual e a do dashboard ainda não foram confirmadas nesse ambiente.

Esses testes verificam condições de qualidade definidas no projeto, mas não garantem, isoladamente, a exatidão de todas as informações.

## 7. Decisões estatísticas complementares

As análises estatísticas são realizadas após o tratamento dos dados.

Foram adotados:

- ANOVA de Welch para comparação entre ofertas formativas;
- Games-Howell para comparações múltiplas entre ofertas;
- Friedman para análise dos mesmos estudantes ao longo dos três trimestres;
- W de Kendall como medida de tamanho de efeito;
- Correção de Holm para controle de comparações múltiplas nos testes globais.

As comparações entre ofertas são restritas à mesma série, disciplina e trimestre.

A ANOVA de Welch pressupõe independência entre grupos e condições amostrais adequadas.

O teste de Friedman considera somente estudantes com três notas válidas.

Games-Howell ajusta as comparações entre pares dentro de cada família. As comparações entre diferentes famílias possuem caráter exploratório.

A correção de Holm é aplicada separadamente ao conjunto de testes globais de Welch e ao conjunto de testes de Friedman.

Os resultados estatísticos são persistidos em tabelas próprias, permitindo que a interface de visualização consulte os resultados previamente calculados.

A auditoria automatizada (`python -m src.validar_estatistica`) foi executada com sucesso no ambiente original e no clone da versão anterior publicada no GitHub. Após as alterações atuais, foi novamente aprovada no ambiente original em 30/11/2026 e no clone independente do commit `7668ea5`: 63 verificações de Welch, 462 de Games-Howell, 91 de Friedman e W de Kendall e 154 ajustes de Holm, totalizando 770 verificações aprovadas. Os resultados demonstram equivalência numérica para os casos avaliados, não validade científica irrestrita. Os detalhes estão em [VALIDACAO.md](VALIDACAO.md).

O p-valor de Friedman utiliza uma aproximação qui-quadrado e deve ser interpretado com cautela, especialmente com apenas três medidas repetidas. A análise de casos completos pode introduzir viés em aplicações reais quando a ausência de notas não é aleatória.

## 8. Governança da camada de consumo

A consulta SQL final (`consultas/resposta_gestor.sql`) utiliza os indicadores previamente materializados na camada Gold. A consulta gerencial deve apenas selecionar, filtrar por dimensões analíticas e ordenar indicadores, sem redefinir a métrica ou os critérios de validade.

O dashboard EduData 2.0 utiliza conexão de leitura ao DuckDB para apresentar indicadores, resultados estatísticos e informações de qualidade.

As regras de classificação, tratamento e cálculo dos indicadores gerenciais pertencem às transformações do pipeline, não à consulta final ou à interface gráfica. As visualizações descritivas complementares, incluindo a distribuição das notas Silver, não substituem a resposta gerencial produzida pela Gold. Os resultados inferenciais são calculados pelo módulo `src/estatistica.py` e persistidos antes do consumo pelo dashboard.

### Centralização dos indicadores anuais de qualidade

O modelo `models/gold/qualidade_anual.sql` foi acrescentado para transferir a agregação anual anteriormente realizada por uma consulta do dashboard para o dbt. O modelo consome `qualidade` e disponibiliza `total`, `validos`, `ausentes` e `quarentena`, com grão anual. O `app_v2.py` consulta esses valores prontos, sem recalcular os totalizadores.

A decisão reduz a duplicação de lógica, facilita a inspeção da linhagem e permite testar os indicadores de qualidade antes do consumo. Os registros com ano inválido ou nulo permanecem contabilizados no modelo, embora a seleção de um ano específico no painel não os inclua.

A matriz de p-valores Games-Howell passou a utilizar uma escala contínua Viridis, sem aplicar um limiar de significância na escala de cores. O gráfico de intervalos utiliza a classificação previamente persistida. A linha de referência 6,0 dos boxplots é apenas uma anotação visual, não um cálculo de indicador.

As páginas de qualidade e Games-Howell foram inspecionadas visualmente após essas alterações no ambiente original. A inspeção não abrange todas as combinações de filtros.

## 9. Limitações e ética

A base utilizada é integralmente sintética, inspirada no desenho metodológico do TCC do IFPR, mas não calibrada com as notas originais.

A utilização de sete disciplinas e 24 estudantes por combinação de oferta e série constitui uma escolha demonstrativa.

Nenhum dado pessoal real de estudante integra o projeto.

Os resultados não representam conclusões sobre estudantes, instituições ou ofertas formativas reais.

As diferenças observadas entre ofertas não demonstram causalidade.

A existência de uma única turma por oferta e série nesta simulação não permite distinguir o efeito da turma do efeito da oferta formativa.

A ferramenta possui finalidade acadêmica e demonstrativa. Sua eventual utilização com dados institucionais reais exigirá autorização, medidas de proteção de dados, validação das regras pedagógicas e avaliação das limitações metodológicas.
