# Mapeamento Técnico — dados.xlsm

> **Extração:** 2026-02-24 | **Origem:** Databricks (notebooks gold) | **Formato:** Excel com macros (.xlsm)

---

## Visão Geral

| Planilha | Registros | Colunas | Granularidade | Descrição |
|---|--:|--:|---|---|
| `ue_unidades_embrapii` | 104 | 23 | 1 linha = 1 Unidade EMBRAPII | Cadastro mestre das UEs |
| `ue_equipe` | 39.613 | 16 | 1 linha = 1 vínculo pessoa × UE | Equipe técnica vinculada a cada UE |
| `ue_contratos_aditivos` | 2.899 | 35 | 1 linha = 1 aditivo contratual | Termos aditivos de projetos |
| `ue_projetos_empresas` | 4.893 | 16 | 1 linha = 1 vínculo projeto × empresa | Empresas participantes por projeto |
| `ue_portfolio_projetos` | 3.961 | 80 | 1 linha = 1 projeto | Portfólio completo de projetos |

---

## Modelo de Relacionamento

```
ue_unidades_embrapii (104 UEs)
  │
  ├──< ue_equipe (39.613 vínculos)
  │     JOIN: co_unidade = co_ue
  │
  └──< ue_portfolio_projetos (3.961 projetos)
        │  JOIN: co_unidade = ue_codigo
        │
        ├──< ue_contratos_aditivos (2.899 aditivos)
        │     JOIN: cod_projeto = cod_projeto
        │     (1.754 projetos distintos possuem aditivos)
        │
        └──< ue_projetos_empresas (4.893 vínculos)
              JOIN: id_projeto = fk_cod_projeto
              OU:   cod_projeto = cod_projeto
              (3.960 projetos, 2.688 empresas distintas)
```

**Cardinalidade:**
- UE → Equipe: **1:N** (média ~381 pessoas/UE)
- UE → Projetos: **1:N** (média ~40 projetos/UE)
- Projeto → Aditivos: **1:N** (1.754 projetos têm de 1 a N aditivos)
- Projeto → Empresas: **1:N** (projetos podem ter múltiplas empresas parceiras)

---

## Detalhamento por Planilha

### 1. `ue_unidades_embrapii` — Cadastro de Unidades

**Chave primária:** `co_unidade` (int, 104 valores únicos)

| Coluna | Tipo | Únicos | Nulos | Descrição |
|---|---|--:|--:|---|
| `co_unidade` | int | 104 | 0 | ID da unidade |
| `unidade_embrapii` | text | 104 | 0 | Nome da UE |
| `sigla` | text | 104 | 0 | Sigla da UE (3 chars) |
| `tipo_instituicao` | text | 7 | 0 | Universidade Federal, Privada, Instituto, etc. |
| `uf` | text | 19 | 0 | Unidade federativa |
| `cidade` | text | 49 | 0 | Cidade sede |
| `data_assinatura_plano_acao` | date | 90 | 0 | Data de credenciamento |
| `nome_projeto_ticket` | text | 104 | 0 | Slug/ticket da UE |
| `latitude` / `longitude` | float | 32 | 27 | Coordenadas geográficas |
| `status_credenciamento` | text | 2 | 0 | Ativo / Inativo |
| `endereco`, `cep` | text/float | — | 11 | Endereço físico |
| `site`, `instagram`, `linkedin`, `facebook`, `twitter`, `youtube` | text | — | var. | Links web e redes sociais |
| `apresentacao` | text | 93 | 11 | Descrição HTML da UE |
| `rede_habilitada` | text | 2 | 0 | SIM / NÃO |
| `log_data_extracao_dados` | date | 1 | 0 | Timestamp da extração |
| `log_databricks_notebook` | text | 1 | 0 | Notebook de origem |

**Responde a:**
- Quantas e quais UEs existem? Onde estão (UF/cidade)?
- Qual o tipo de instituição de cada UE?
- Quando cada UE foi credenciada?
- Quais UEs estão ativas/inativas?
- Distribuição geográfica das UEs

---

### 2. `ue_equipe` — Equipe Técnica

**Chave primária:** `co_pessoa` + `co_ue` (vínculo)

| Coluna | Tipo | Únicos | Nulos | Descrição |
|---|---|--:|--:|---|
| `co_ue` | int | 102 | 0 | FK → `ue_unidades_embrapii.co_unidade` |
| `unidade_embrapii` | text | 102 | 0 | Nome da UE (desnormalizado) |
| `status_credenciamento` | text | 2 | 0 | Status da UE |
| `co_pessoa` | int | 27.737 | 0 | ID da pessoa |
| `cpf` | text | 27.032 | 0 | CPF (mascarado) |
| `nome` | text | 27.317 | 0 | Nome completo |
| `titulacao` | text | 7 | 0 | Doutorado, Mestrado, Graduação, etc. |
| `formacao_academica` | text | 5.769 | 49 | Área de formação |
| `link_lattes` | text | 17.594 | 12.124 | Link currículo Lattes |
| `atividade_funcao` | text | 19 | 0 | Pesquisador, Bolsista, Gestor, etc. |
| `data_entrada` | date | 2.403 | 0 | Início do vínculo |
| `data_saida` | date | 1.831 | 26.237 | Fim do vínculo (null = ativo) |
| `ativo` | text | 2 | 0 | Ativo / Inativo |
| `disponibilidade` | int | 168 | 0 | Horas de disponibilidade |

**Responde a:**
- Qual o tamanho da equipe de cada UE?
- Qual a titulação predominante? (Doutores, Mestres…)
- Quais funções/atividades existem na equipe?
- Qual o turnover (entrada/saída) de pessoal?
- Quais áreas de formação concentram mais pesquisadores?
- Quantas pessoas únicas atuam no sistema EMBRAPII?

---

### 3. `ue_contratos_aditivos` — Aditivos Contratuais

**Chave primária:** `id_aditivo` (int, 2.899 únicos)

| Coluna | Tipo | Únicos | Nulos | Descrição |
|---|---|--:|--:|---|
| `id_aditivo` | int | 2.899 | 0 | PK do aditivo |
| `cod_projeto` | text | 1.754 | 0 | FK → `ue_portfolio_projetos.cod_projeto` |
| `adt_ultimo_aditivo` | text | 2 | 0 | Sim/Não — se é o aditivo vigente |
| `adt_data_termo_aditivo` | date | 1.519 | 0 | Data de assinatura do aditivo |
| `adt_observacoes` | text | 621 | 2.157 | Observações gerais |
| `adt_condicoes_contratuais` | text | 1.789 | 803 | Condições alteradas |
| `adt_alteracao_objetivo` | text | 1.037 | 1.383 | Alteração do objeto |
| `adt_dat_inicio_vigencia` | date | 1.066 | 0 | Início da vigência pós-aditivo |
| `adt_dat_fim_vigencia` | date | 1.429 | 0 | Fim da vigência pós-aditivo |
| `adt_trl_inicial` / `adt_trl_final` | int | 8 | 0 | TRL (Technology Readiness Level) |
| `adt_macroentregas` | int | 18 | 0 | Nº de macroentregas |
| `adt_vlr_embrapii` | float | 1.881 | 0 | Valor EMBRAPII no aditivo |
| `adt_vlr_empresa` | float | 1.872 | 0 | Valor empresa no aditivo |
| `adt_vlr_unidade_embrapii` | float | 1.814 | 0 | Valor contrapartida UE |
| `adt_vlr_total` | float | 1.939 | 0 | Valor total do aditivo |
| `alt_vlr_*` | text | 2 | 0 | Flags Sim/Não indicando o que foi alterado |
| `alt_vlr_*_vlr` | float | var. | 0 | Delta (diferença) dos valores alterados |
| `alt_trl_*`, `alt_dat_*` | text | 2 | 0 | Flags de alteração de TRL e datas |
| `alt_dat_inicio_delta_dias` | int | 70 | 0 | Dias de alteração no início |
| `alt_dat_fim_delta_dias` | int | 434 | 0 | Dias de alteração no fim |

**Responde a:**
- Quantos aditivos cada projeto possui?
- Qual o impacto financeiro dos aditivos (delta de valores)?
- Quanto tempo os projetos são estendidos em média?
- Quais condições contratuais são mais alteradas?
- Qual a evolução de TRL nos aditivos?
- Quais projetos tiveram alteração de valor EMBRAPII/empresa?

---

### 4. `ue_projetos_empresas` — Empresas dos Projetos

**Chave primária:** `pk_cod_id` (int, 4.893 únicos)

| Coluna | Tipo | Únicos | Nulos | Descrição |
|---|---|--:|--:|---|
| `pk_cod_id` | int | 4.893 | 0 | PK do vínculo |
| `fk_cod_projeto` | int | 3.960 | 0 | FK → `ue_portfolio_projetos.id_projeto` |
| `fk_cod_empresa` | int | 2.688 | 0 | ID da empresa |
| `cod_projeto` | text | 3.960 | 0 | Código textual do projeto |
| `empresa_cnpj` | text | 2.688 | 0 | CNPJ da empresa |
| `empresa_nome` | text | 2.562 | 0 | Razão social |
| `empresa_uf` | text | 28 | 75 | UF da empresa |
| `empresa_data_abertura` | date | 2.227 | 50 | Data de abertura na Receita |
| `empresa_regiao` | text | 5 | 80 | Região (Sudeste, Sul, etc.) |
| `empresa_faturamento` | text | 901 | 0 | Faturamento bruto |
| `empresa_faturamento_faixa` | text | 9 | 0 | Faixa de faturamento |
| `empresa_porte` | text | 6 | 0 | Grande, Média, Micro, Pequena, etc. |
| `empresa_cnae` | text | 538 | 53 | Código CNAE |
| `empresa_cnae_descricao` | text | 538 | 53 | Descrição do CNAE |

**Distribuição de porte:**
| Porte | Registros |
|---|--:|
| Grande | 1.519 |
| Média | 1.260 |
| Microempresa | 1.032 |
| Pequena | 666 |
| Não encontrado | 238 |
| Não informado | 178 |

**Responde a:**
- Quais empresas participam de projetos EMBRAPII?
- Qual o porte predominante das empresas parceiras?
- Quais setores (CNAE) mais demandam projetos?
- Qual a distribuição regional das empresas?
- Quais empresas são recorrentes (participam de múltiplos projetos)?
- Qual o faturamento médio das empresas por faixa?

---

### 5. `ue_portfolio_projetos` — Portfólio de Projetos (tabela central)

**Chave primária:** `id_projeto` (int, 3.960 únicos) | **Chave alternativa:** `cod_projeto` (text)

#### Bloco: Identificação do Projeto

| Coluna | Tipo | Únicos | Descrição |
|---|---|--:|---|
| `id_projeto` | int | 3.960 | PK numérica |
| `cod_projeto` | text | 3.960 | Código no formato PXXX-AAMM.NNNN |
| `cod_projeto_interno` | text | 3.868 | Nome interno/comercial |
| `cod_prospeccao_id` | int | 3.836 | ID da prospecção |
| `cod_negociacao_id` | int | 3.960 | ID da negociação |
| `cod_negociacao` | text | 3.960 | Código da negociação |

#### Bloco: Dados do Projeto

| Coluna | Tipo | Únicos | Descrição |
|---|---|--:|---|
| `proj_status` | text | 7 | Concluído, Em andamento, Encerrado, Cancelado, Atrasado, Suspenso, Desqualificado |
| `proj_titulo` | text | 3.935 | Título do projeto |
| `proj_titulo_publico` | text | 3.920 | Título público |
| `proj_descricao_publica` | text | 3.915 | Descrição pública |
| `proj_objetivo` | text | 3.937 | Objetivo detalhado |
| `proj_observacoes` | text | 359 | Observações (maioria nulo) |
| `dt_contrato` | date | 1.731 | Data do contrato |
| `dt_inicio` | date | 1.631 | Data de início |
| `dt_termino` | date | 1.945 | Data de término |
| `qtd_macroentrega` | int | 14 | Nº de macroentregas |
| `qtd_estudante` | int | 29 | Nº de estudantes envolvidos |
| `qtd_aditivo` | int | 7 | Nº de aditivos |

**Status dos projetos:**
| Status | Qtd |
|---|--:|
| Concluído | 1.844 |
| Em andamento | 1.277 |
| Encerrado | 609 |
| Cancelado | 145 |
| Atrasado | 68 |
| Suspenso | 15 |
| Desqualificado | 3 |

#### Bloco: Unidade EMBRAPII (desnormalizado)

| Coluna | Tipo | Descrição |
|---|---|---|
| `ue_codigo` | int | FK → `ue_unidades_embrapii.co_unidade` |
| `ue_nome` | text | Nome da UE |
| `ue_sigla` | text | Sigla |
| `ue_ticket` | text | Slug |
| `ue_status` | text | Ativo/Inativo |
| `ue_uf` | text | UF da UE |
| `ue_tipo_instituicao` | text | Tipo de instituição |

#### Bloco: Financeiro / Parceria

| Coluna | Tipo | Descrição |
|---|---|---|
| `fin_parceria` | text | Nome da parceria (ex: EMBRAPII CG, Rota 2030) |
| `fin_uso_recurso_obrigatorio` | text | Lei de Informática, Rota 2030, etc. |
| `fin_call` | text | Chamada/contrato (Contrato de Gestão 1, 2…) |
| `fin_modalidade_financiamento` | text | Modalidade (EMBRAPII, Sebrae, etc.) |
| `fin_parceiro` | text | Parceiro (MEC, MCTI, etc.) |
| `fin_macro_contrato` | text | Tipo macro de contrato |
| `fin_contrato` | text | Contrato específico |
| `fin_contrato_eixo` | text | Eixo do contrato (IFs e UFs, etc.) |
| `fin_contrato_eixo_regra` | text | Regra do eixo |
| `fin_sebrae` | text | Se é projeto Sebrae (Sim/Não) |
| `fin_sebrae_*` | text | Campos específicos para projetos Sebrae |

#### Bloco: Valores (Nominal e Corrigido IPCA)

| Coluna | Sum (R$) | Média (R$) | Descrição |
|---|--:|--:|---|
| `vlr_nominal_embrapii` | 2.256.198.836 | 569.603 | Aporte EMBRAPII |
| `vlr_nominal_empresa` | 3.055.533.520 | 771.405 | Aporte empresa |
| `vlr_nominal_sebrae` | 178.193.811 | 151.913 | Aporte Sebrae (1.173 projetos) |
| `vlr_nominal_ue` | 997.443.734 | 251.816 | Contrapartida UE |
| `vlr_nominal_total` | 6.486.542.724 | 1.637.602 | Valor total |
| `vlr_ipca_*` | — | — | Mesmas colunas corrigidas pelo IPCA |

#### Bloco: Empresas (sumarizado)

| Coluna | Tipo | Descrição |
|---|---|---|
| `empresas_lista` | text | Lista formatada com porte, UF, CNPJ e nome |
| `empresas_n_empresas` | int | Nº de empresas no projeto |
| `empresas_tem_micro_pequena` | flag | Se tem micro/pequena empresa |
| `empresas_tem_media` | flag | Se tem média empresa |
| `empresas_tem_grande` | flag | Se tem grande empresa |
| `empresas_por_regiao` | text | Distribuição regional (no, ne, co, se, su) |

#### Bloco: Classificação Tecnológica

| Coluna | Tipo | Descrição |
|---|---|---|
| `cl_tipo_projeto` | text | Produto, Processo ou Produto e Processo |
| `cl_trl_inicial` / `cl_trl_final` | int | TRL inicial e final (1-9) |
| `cl_areaaplic_n1` / `cl_areaaplic_n2` | text | Área de aplicação (nível 1 e 2) |
| `cl_techab_n1` / `cl_techab_n2` | text | Tecnologia habilitadora (nível 1 e 2) |
| `cl_entregavel_n1` | text | Tipo de entregável |
| `cl_bioeconomia_n1` | text | Classificação bioeconomia |
| `cl_combustivel_futuro_n1` | text | Combustível do futuro |
| `cl_descarbonizacao_n1` | text | Descarbonização |
| `cl_pte_n1` | text | Plataformas Tecnológicas Estratégicas |
| `cl_mover_n1` | text | Programa Mover |
| `cl_tecverde_n1` / `cl_tecverde_n2` | text | Tecnologias verdes |
| `cl_sist_energeticos_n1` / `n2` / `n3` | text | Sistemas energéticos |
| `cl_matriz_desafios_min_saude_n1` | text | Matriz de desafios Min. da Saúde |
| `tags_cods` / `tags_nomes` | text | Tags de classificação |

**Responde a:**
- Qual o valor total investido pela EMBRAPII / empresas / UEs?
- Qual o ticket médio dos projetos?
- Quais UEs têm mais projetos? Qual o valor movimentado por UE?
- Qual a distribuição de status dos projetos?
- Quais áreas de aplicação e tecnologias habilitadoras são mais demandadas?
- Qual a evolução temporal de contratação (dt_contrato)?
- Qual a participação do Sebrae?
- Qual o nível TRL médio dos projetos?
- Quais são os projetos por modalidade de financiamento e parceria?
- Quais classificações temáticas (bioeconomia, descarbonização, Mover, etc.) são mais frequentes?
- Quantos estudantes são envolvidos nos projetos?

---

## Perguntas-Chave que o Dataset Responde

### Sobre Unidades EMBRAPII
1. Quantas UEs existem e qual sua distribuição geográfica?
2. Qual o tipo de instituição (federal, privada, instituto) de cada UE?
3. Qual UE possui a maior equipe técnica? Qual a titulação predominante?
4. Qual o volume financeiro movimentado por cada UE?

### Sobre Projetos
5. Quantos projetos existem por status (concluído, em andamento, cancelado)?
6. Qual a evolução temporal de contratação de projetos?
7. Qual o ticket médio por projeto? Qual a composição financeira (EMBRAPII × empresa × UE)?
8. Quais projetos foram aditados e qual o impacto em prazo e valor?
9. Qual o TRL médio inicial e final dos projetos?

### Sobre Empresas
10. Quantas empresas únicas participam do sistema EMBRAPII?
11. Qual o porte predominante das empresas parceiras?
12. Quais setores (CNAE) mais demandam projetos de inovação?
13. Quais empresas são recorrentes (participam de múltiplos projetos)?
14. Qual a distribuição regional das empresas parceiras?

### Sobre Valores e Investimento
15. Qual o investimento total acumulado (nominal e corrigido IPCA)?
16. Qual a proporção do investimento EMBRAPII vs empresa vs UE?
17. Qual a participação do Sebrae nos investimentos?
18. Quais modalidades de financiamento concentram mais recursos?

### Cruzamentos Avançados
19. UE × Porte de empresa: quais UEs atraem mais grandes empresas?
20. Área tecnológica × Região: onde se concentra cada tipo de projeto?
21. Aditivos × Valor: projetos aditados têm valor médio maior?
22. Equipe × Volume de projetos: UEs com mais pesquisadores produzem mais?
