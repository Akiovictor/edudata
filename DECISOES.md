# Decisões de governança — EduData 2.0

## 1. Contextualização e pergunta de negócio

O EduData é um projeto de engenharia e governança de dados aplicado à análise do desempenho acadêmico no Ensino Médio, inspirado em uma pesquisa desenvolvida no IFPR sobre a comparação entre diferentes ofertas formativas.

O projeto busca responder à seguinte pergunta de negócio:

**Quais disciplinas e ofertas formativas apresentam os maiores percentuais de estudantes com notas abaixo da referência pedagógica, considerando a série e o trimestre letivo?**

Complementarmente, são analisadas a evolução trimestral do desempenho e as diferenças estatísticas entre as ofertas formativas.

O percentual de estudantes abaixo da referência constitui uma métrica derivada, inexistente nas fontes originais, calculada na camada Gold.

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

A camada Gold disponibiliza indicadores previamente calculados para consultas SQL e visualizações.

### Justificativa

A separação em camadas permite distinguir os dados recebidos das informações tratadas e dos resultados disponibilizados aos gestores.

O Delta Lake foi escolhido para preservar o histórico das versões e permitir consultas retrospectivas por meio de Time Travel.

O DuckDB foi escolhido por permitir processamento analítico local, sem necessidade de infraestrutura de servidores ou serviços externos.

Um snapshot técnico das tabelas Delta é carregado no esquema Bronze do DuckDB sem aplicação de regras de negócio, permitindo que o dbt realize as transformações diretamente em SQL.

A solução evita a necessidade de Apache Spark e extensões remotas.

O pipeline foi desenvolvido como uma prova de conceito reproduzível. A reconstrução remove somente os artefatos derivados locais e recria três commits Delta a partir dos arquivos de entrada. Não se trata de um sistema incremental de produção.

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
| Gold — evolução | Estudante × disciplina × ano |
| ANOVA de Welch | Ano × série × disciplina × trimestre |
| Games-Howell | Ano × série × disciplina × trimestre × par de ofertas |
| Friedman | Ano × série × disciplina × oferta |

Na tabela Gold de indicadores, uma linha representa, por exemplo, o desempenho dos estudantes da primeira série de Desenvolvimento de Sistemas, em Matemática, no primeiro trimestre de 2026.

A turma permanece disponível na camada Silver, mas não integra o grão da tabela principal de indicadores. Portanto, os resultados principais não distinguem diferentes turmas pertencentes à mesma oferta e série.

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

A escolha inadequada poderia produzir uma interpretação equivocada do desempenho acadêmico e direcionar incorretamente uma intervenção pedagógica.

### Responsabilidade pela decisão

A interpretação institucional deverá ser validada pela coordenação pedagógica e pela secretaria escolar, responsáveis pelos procedimentos de avaliação e lançamento das notas.

A implementação técnica é responsabilidade da equipe de engenharia de dados.

A referência de 6,0 utilizada no projeto constitui um parâmetro demonstrativo de acompanhamento pedagógico, não uma regra oficial de aprovação escolar.

## 5. Decisão 4 — Destino dos registros inválidos

Optou-se pela preservação dos registros inválidos em uma tabela de quarentena, em vez de sua exclusão definitiva.

| Problema identificado | Tratamento |
|---|---|
| Nota fora do intervalo de 0 a 10 | Quarentena |
| Texto não numérico inválido | Quarentena |
| Turma desconhecida | Quarentena |
| Disciplina desconhecida | Quarentena |
| Duplicatas excedentes | Quarentena |
| Notas válidas conflitantes | Quarentena, sem escolha arbitrária |
| Turmas conflitantes | Quarentena |
| Ausência de nota | Classificação NAO_AVALIADO |
| Ausência superada por nota válida | Registro excedente encaminhado à quarentena |

Quando existem duplicatas exatas após a normalização, mantém-se a primeira ocorrência e registram-se as ocorrências excedentes na quarentena.

Os registros inválidos preservam as informações de origem e linha, permitindo auditoria e investigação.

### Justificativa

O descarte definitivo impediria a identificação posterior das causas das inconsistências.

A substituição indiscriminada dos valores inválidos por zero ou por uma média introduziria informações artificiais e poderia alterar os resultados acadêmicos.

A quarentena permite preservar os registros problemáticos sem comprometer os indicadores disponibilizados na camada Gold.

A camada Bronze nunca é corrigida diretamente.

O teste de conciliação verifica se todos os registros brutos possuem um destino no processo de tratamento, evitando perdas silenciosas de informações.

## 6. Qualidade dos dados

O projeto utiliza testes automatizados do dbt para verificar:

- Integridade dos identificadores;
- Ausência de duplicidades nas chaves tratadas;
- Valores permitidos;
- Integridade referencial;
- Limites válidos das notas;
- Conciliação entre os registros recebidos e processados.

Na execução local validada, os 19 testes de qualidade foram aprovados e os oito modelos SQL foram construídos sem erros.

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

## 8. Governança da camada de consumo

A consulta SQL final utiliza os indicadores previamente materializados na camada Gold.

O dashboard EduData 2.0 utiliza conexão de leitura ao DuckDB para apresentar indicadores, resultados estatísticos e informações de qualidade.

As regras de classificação, tratamento e cálculo dos indicadores não são transferidas para a consulta gerencial ou para a interface gráfica.

## 9. Limitações e ética

A base utilizada é integralmente sintética, inspirada no desenho metodológico do TCC do IFPR, mas não calibrada com as notas originais.

A utilização de sete disciplinas e 24 estudantes por combinação de oferta e série constitui uma escolha demonstrativa.

Nenhum dado pessoal real de estudante integra o projeto.

Os resultados não representam conclusões sobre estudantes, instituições ou ofertas formativas reais.

As diferenças observadas entre ofertas não demonstram causalidade.

A existência de uma única turma por oferta e série nesta simulação não permite distinguir o efeito da turma do efeito da oferta formativa.

A ferramenta possui finalidade acadêmica e demonstrativa. Sua eventual utilização com dados institucionais reais exigirá autorização, medidas de proteção de dados, validação das regras pedagógicas e avaliação das limitações metodológicas.