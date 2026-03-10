# AutoDeck — Gerador de Apresentações EMBRAPII

O **AutoDeck** é uma aplicação desktop que automatiza a geração de apresentações PowerPoint e relatórios PDF a partir dos dados institucionais da EMBRAPII. Em vez de montar slides manualmente, o usuário seleciona filtros, escolhe quais slides quer incluir e exporta uma apresentação completa em segundos.

---

## Sumário

1. [O que é o AutoDeck](#o-que-é-o-autodeck)
2. [Como funciona na prática](#como-funciona-na-prática)
3. [Arquitetura e organização do projeto](#arquitetura-e-organização-do-projeto)
4. [Tecnologias utilizadas](#tecnologias-utilizadas)
5. [Tipos de apresentação disponíveis](#tipos-de-apresentação-disponíveis)
6. [Slides disponíveis](#slides-disponíveis)
7. [Sistema de filtros](#sistema-de-filtros)
8. [Tutorial de uso passo a passo](#tutorial-de-uso-passo-a-passo)
9. [Ficha por UE (Relatório PDF)](#ficha-por-ue-relatório-pdf)
10. [Modo Apresentação](#modo-apresentação)
11. [Atualização de dados (Refresh)](#atualização-de-dados-refresh)
12. [Exportação de dados para Excel](#exportação-de-dados-para-excel)
13. [Estrutura de pastas](#estrutura-de-pastas)
14. [Build e distribuição](#build-e-distribuição)
15. [Pré-requisitos para desenvolvimento](#pré-requisitos-para-desenvolvimento)
16. [Como rodar em desenvolvimento](#como-rodar-em-desenvolvimento)

---

## O que é o AutoDeck

O AutoDeck foi criado para resolver um problema recorrente: a elaboração manual de apresentações institucionais da EMBRAPII, que envolve coletar dados de diversas fontes, calcular indicadores e preencher dezenas de slides com números atualizados.

Com o AutoDeck, todo esse processo é automatizado. A aplicação:

- **Lê os dados** de uma planilha Excel centralizada (`dados.xlsm`) que contém informações sobre Unidades EMBRAPII, projetos, empresas, equipe e contratos.
- **Aplica filtros** definidos pelo usuário (período, UF, contrato, parceiro, status do projeto, porte da empresa, etc.).
- **Gera slides** preenchidos automaticamente a partir de templates PowerPoint, incluindo gráficos e indicadores calculados.
- **Exporta** a apresentação final em PowerPoint (.pptx) ou PDF.
- **Gera fichas individuais** de cada Unidade EMBRAPII em formato PDF retrato.

---

## Como funciona na prática

O fluxo principal do AutoDeck é simples:

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  1. Abrir app   │ ──▶ │  2. Aplicar      │ ──▶ │  3. Selecionar   │
│  (dados carregam│     │     filtros      │     │     slides       │
│   automaticamente)    │                  │     │                  │
└─────────────────┘     └──────────────────┘     └──────────────────┘
                                                          │
                                                          ▼
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  6. Arquivo     │ ◀── │  5. Clicar em    │ ◀── │  4. Visualizar   │
│     salvo!      │     │     Exportar     │     │     preview      │
└─────────────────┘     └──────────────────┘     └──────────────────┘
```

1. **Ao abrir**, o app carrega automaticamente todos os dados da planilha e exibe um resumo geral no painel direito.
2. **O usuário aplica filtros** para restringir os dados (por exemplo: somente projetos de 2023 a 2025, estado SP, em andamento).
3. **Escolhe uma apresentação** (Geral, Políticas Públicas, Recursos Financeiros, etc.) ou personaliza quais slides incluir.
4. **Visualiza o preview** de cada slide no painel central antes de exportar.
5. **Exporta** clicando no botão de download — o app gera o arquivo e abre o dialog para salvar.
6. **O arquivo está pronto** para uso.

---

## Arquitetura e organização do projeto

O AutoDeck é composto por três camadas que se comunicam entre si:

```
┌──────────────────────────────────────────────────┐
│              Electron (Shell Desktop)              │
│  Janela nativa · Menus · Dialogs de salvar arquivo│
│──────────────────────────────────────────────────│
│              React (Interface gráfica)             │
│  Painéis · Filtros · Preview · Filmstrip · Export │
│──────────────────────────────────────────────────│
│         IPC JSON (stdin/stdout)                   │
│──────────────────────────────────────────────────│
│              Python (Motor de dados)               │
│  Leitura Excel · Cálculos · Geração PPTX/PDF     │
└──────────────────────────────────────────────────┘
```

- **Electron** é o container desktop — abre a janela, gerencia o ciclo de vida da aplicação e faz a ponte entre a interface e o Python.
- **React** (via Vite) é toda a interface visual que o usuário vê e interage.
- **Python** roda em background como um processo separado. Recebe comandos via JSON, processa os dados e retorna resultados (resumos, previews em imagem, arquivos gerados).

A comunicação entre React e Python acontece via protocolo IPC: o Electron envia mensagens JSON pela entrada padrão (stdin) do processo Python e recebe respostas pela saída padrão (stdout). Cada mensagem tem um `_id` para parear pedido e resposta.

---

## Tecnologias utilizadas

| Camada | Tecnologia | Para que serve |
|--------|-----------|---------------|
| Desktop | **Electron 33** | Empacota tudo como app Windows nativo |
| Interface | **React 19** | Componentes visuais e interatividade |
| Build frontend | **Vite 6** | Compilação rápida do React |
| Estado global | **Zustand 5** | Gerencia filtros, slides, previews, etc. |
| Motor de dados | **Python 3 + Pandas** | Lê e processa a planilha de dados |
| Geração PPTX | **python-pptx** | Preenche templates PowerPoint |
| Geração PDF | **ReportLab** | Gera fichas de UE em PDF |
| Preview de slides | **PyMuPDF (fitz)** | Converte PPTX/PDF em imagem para preview |
| Refresh de dados | **xlwings** | Atualiza conexões da planilha Excel |
| Conversão PDF | **win32com** | Usa o PowerPoint instalado para converter PPTX em PDF |
| Empacotamento | **electron-builder + PyInstaller** | Gera o instalador Windows |

---

## Tipos de apresentação disponíveis

O AutoDeck vem com 5 presets de apresentação prontos:

| Apresentação | Descrição | Formato | Slides incluídos |
|---|---|---|---|
| **Apresentação Geral** | Visão completa com todos os indicadores | PPTX | Todos os 17 slides + Capa + Metadados |
| **Políticas Públicas** | Recursos humanos e projetos alinhados à Nova Indústria Brasil | PPTX | Recursos Humanos, Projetos NIB |
| **Recursos Financeiros** | Características de projetos por valor, RH, NIB e Brasil Mais Produtivo | PPTX | Caract. Projetos Valor, RH, NIB, Brasil+ |
| **Centros de Competência** | Centros de Competência EMBRAPII no Brasil | PPTX | Centros de Competência |
| **Ficha por UE** | Ficha completa de uma Unidade EMBRAPII | PDF | Relatório individual por UE |

Ao selecionar uma apresentação, os slides padrão são automaticamente selecionados. O usuário pode personalizar a seleção, adicionando ou removendo slides individualmente.

---

## Slides disponíveis

Cada slide é gerado a partir de um template PowerPoint próprio. O Python calcula os indicadores e preenche os placeholders automaticamente.

| # | Slide | O que mostra |
|---|-------|-------------|
| 1 | **Capa** | Slide de abertura com logo e título |
| 2 | **Projetos de PD&I** | Panorama geral: projetos contratados, empresas e investimentos |
| 3 | **Números Gerais** | Evolução anual de projetos contratados, concluídos e valores (com gráfico) |
| 4 | **Evolução da Contratação** | Evolução anual do nº de projetos e valor investido (com gráfico) |
| 5 | **Recebimento de Recursos** | Recursos por macrocontrato (BNDES, CG, Mover, PPI, Sebrae) por ano (com gráfico) |
| 6 | **Unidades EMBRAPII** | Unidades credenciadas, tipo de instituição, natureza pública/privada (com gráfico) |
| 7 | **Unidades no Brasil** | Mapa estático das unidades por região |
| 8 | **Números por Região** | Empresas, projetos, valores e unidades por região |
| 9 | **Números por Região das Empresas** | Empresas, projetos e valores por região da empresa (com gráfico) |
| 10 | **Empresas Apoiadas** | Porte, seção industrial, UFs e municípios (com gráfico) |
| 11 | **Características Gerais das Empresas** | Empresas por região e faixa de faturamento (com gráfico) |
| 12 | **Características dos Projetos** | Tecnologia habilitadora e área de aplicação (com gráfico) |
| 13 | **Características dos Projetos (Valor)** | Valor por tecnologia habilitadora e área de aplicação (com gráfico) |
| 14 | **Recursos Humanos** | Evolução de colaboradores, titulação e escolaridade (com gráfico) |
| 15 | **Projetos Alinhados à NIB** | Projetos por missão da Nova Indústria Brasil |
| 16 | **Brasil Mais Produtivo** | Evolução, porte e seção industrial das empresas (com gráfico) |
| 17 | **Recebimento de Recursos (Parceiro)** | Recursos por parceiro (BNDES, MCTI, MDIC, etc.) por ano (com gráfico) |
| 18 | **Centros de Competência** | Mapa dos 9 Centros de Competência no Brasil |
| 19 | **Metadados** | Fonte, data de atualização, filtros aplicados |

---

## Sistema de filtros

O AutoDeck possui um sistema robusto de filtros divididos em duas categorias:

### Filtros primários

| Filtro | Descrição |
|--------|-----------|
| **Período (Data de Contratação)** | Faixa de anos (de/até) |
| **UF** | Estado da Unidade EMBRAPII |
| **Unidade EMBRAPII** | Selecionar UE específica |
| **Contrato** | Tipo de contrato |
| **Parceiro** | Parceiro institucional |
| **Sebrae** | Filtro por projetos Sebrae |
| **Sebrae Contrato** | Contrato específico Sebrae |

### Filtros secundários

| Filtro | Descrição |
|--------|-----------|
| **Status** | Status do projeto (Em andamento, Concluído, Encerrado, Cancelado) |
| **Tipo Projeto** | Classificação do tipo de projeto |
| **Entregável** | Tipo de entregável |
| **Tipo Instituição** | Universidade Federal, Privada, Instituto, SENAI |
| **Modalidade** | Modalidade de financiamento |
| **Parceria** | Tipo de parceria |
| **Porte** | Porte da empresa (MEI, ME, EPP, Média, Grande) |
| **Região** | Região geográfica da empresa |
| **Área Aplicação** | Área de aplicação do projeto |
| **Tec. Habilitadora** | Tecnologia habilitadora utilizada |
| **Bioeconomia** | Projetos de bioeconomia |
| **Nova Indústria Brasil** | Alinhamento à NIB |

Todos os filtros são dinâmicos — as opções são carregadas a partir dos dados reais da planilha. Ao mudar qualquer filtro, o resumo e os previews atualizam automaticamente.

---

## Tutorial de uso passo a passo

### 1. Abrindo o aplicativo

Ao abrir o AutoDeck, uma tela de carregamento (splash) aparece enquanto o sistema inicializa o motor Python e carrega os dados. Quando pronto, a interface principal é exibida com três painéis:

- **Painel esquerdo**: lista de slides e filtros
- **Painel central**: preview do slide selecionado e filmstrip (miniaturas)
- **Painel direito**: resumo numérico dos dados filtrados

### 2. Escolhendo a apresentação

Na **barra superior (TopBar)**, há um seletor de apresentação. Escolha uma das opções:

- **Apresentação Geral** — inclui todos os slides, ideal para visão completa
- **Políticas Públicas** — foco em recursos humanos e projetos NIB
- **Recursos Financeiros** — foco em valores e investimentos
- **Centros de Competência** — apenas o slide de centros
- **Ficha por UE** — muda para o modo de relatório individual por unidade

Ao selecionar, os slides correspondentes são automaticamente ativados no painel esquerdo.

### 3. Aplicando filtros

No **painel esquerdo**, clique na aba **"Filtros"** para abrir o painel de filtros. Os filtros primários aparecem diretamente. Para acessar filtros secundários (mais avançados), expanda a seção correspondente.

Exemplos de uso:

- Para gerar uma apresentação apenas do estado de São Paulo: selecione **UF = SP**
- Para ver apenas projetos de 2023 a 2025: ajuste o **Período** para "De: 2023" e "Até: 2025"
- Para filtrar por projetos em andamento: selecione **Status = Em andamento**

O painel direito atualiza automaticamente com o resumo dos dados filtrados (total de UEs, projetos, empresas, valores de investimento, etc.).

### 4. Personalizando slides

Ainda no painel esquerdo, na aba **"Slides"**, você verá todos os slides disponíveis com checkboxes. Os slides da apresentação selecionada já vêm marcados, mas você pode:

- **Desmarcar** slides que não quer incluir
- **Marcar** slides adicionais que deseja incluir
- **Clicar** em um slide para ver seu preview no painel central

### 5. Visualizando o preview

Ao clicar em um slide no painel esquerdo (ou na filmstrip do painel central), o **preview** do slide é exibido no centro da tela em proporção 16:9.

O preview mostra exatamente como o slide ficará no PowerPoint, já preenchido com os dados filtrados.

A **filmstrip** na parte inferior do painel central mostra miniaturas de todos os slides ativos, permitindo navegação rápida.

### 6. Exportando a apresentação

Para exportar, clique no botão **"Exportar"** na barra superior ou no painel direito. O sistema:

1. Abre um dialog para você escolher onde salvar o arquivo
2. Gera todos os slides selecionados com os dados filtrados
3. Monta a apresentação final (PPTX ou PDF conforme a apresentação escolhida)
4. Salva no local escolhido
5. Exibe uma notificação de sucesso

### 7. Modo Apresentação (F5)

Clique no botão **"Apresentar"** na barra superior (ou pressione **F5**) para entrar no modo de apresentação em tela cheia. Navegue com as setas do teclado ou clicando nos controles.

---

## Ficha por UE (Relatório PDF)

A **Ficha por UE** é um modo especial que gera um relatório PDF retrato com informações detalhadas de uma Unidade EMBRAPII específica.

### Como usar

1. Selecione **"Ficha por UE"** no seletor de apresentação
2. No painel esquerdo, aparecerá uma **lista de todas as UEs** disponíveis
3. Clique na UE desejada — o preview da ficha aparece no painel central
4. Clique em **"Exportar PDF"** para salvar o relatório

A ficha inclui informações como: dados cadastrais da UE, projetos contratados, valores investidos, empresas parceiras, equipe e indicadores de desempenho.

---

## Modo Apresentação

O AutoDeck possui um modo de apresentação integrado que permite visualizar os slides em tela cheia, sem precisar abrir o PowerPoint:

- **Ativar**: clique em "Apresentar" na TopBar ou pressione **F5**
- **Navegar**: use as setas do teclado (← →) ou clique nas laterais da tela
- **Sair**: pressione **Esc**

---

## Atualização de dados (Refresh)

O botão **"Refresh"** na barra superior atualiza os dados da planilha. O processo:

1. Abre a planilha `dados.xlsm` no Excel (via xlwings)
2. Executa `RefreshAll()` para atualizar todas as conexões de dados
3. Salva a planilha
4. Recarrega os dados no AutoDeck

> **Requisito**: o Microsoft Excel precisa estar instalado no computador para que o refresh funcione. Se o Excel não estiver instalado, os dados da última atualização continuam disponíveis.

---

## Exportação de dados para Excel

Além de gerar apresentações, o AutoDeck permite exportar os dados de cada slide individualmente para Excel (.xlsx). Isso é útil para análises adicionais ou para usar os dados em outros relatórios.

Para exportar: selecione um slide, clique no botão **"Excel"** que aparece acima do preview.

---

## Estrutura de pastas

```
AutoDeck/
├── main.js                     # Processo principal do Electron
├── preload.js                  # Bridge de segurança (IPC)
├── package.json                # Configuração Node.js e scripts
├── vite.config.js              # Configuração do Vite (build frontend)
├── electron-builder.yml        # Configuração de empacotamento
├── requirements.txt            # Dependências Python
├── dados.xlsm                  # Fonte de dados (planilha EMBRAPII)
├── tutorial.mp4                # Vídeo tutorial embutido no app
│
├── frontend/                   # Interface React
│   ├── index.html              # HTML base
│   └── src/
│       ├── main.jsx            # Entrada do React
│       ├── App.jsx             # Componente raiz
│       ├── store.js            # Estado global (Zustand)
│       ├── api.js              # Chamadas IPC ao Python
│       ├── styles.css          # Estilos globais
│       ├── config/
│       │   ├── slides.js       # Registro de slides (17 + 2 especiais)
│       │   ├── apresentacoes.js # 5 presets de apresentação
│       │   └── filtros.js      # Definição dos filtros
│       ├── components/
│       │   ├── TopBar.jsx      # Barra superior (logo, seletor, ações)
│       │   ├── LeftPanel.jsx   # Painel esquerdo (slides + filtros)
│       │   ├── CenterPanel.jsx # Painel central (preview + filmstrip)
│       │   ├── RightPanel.jsx  # Painel direito (resumo numérico)
│       │   ├── FilterPanel.jsx # Painel expandido de filtros
│       │   ├── PresentationMode.jsx # Modo apresentação (F5)
│       │   ├── Toast.jsx       # Notificações
│       │   ├── TutorialModal.jsx # Modal do vídeo tutorial
│       │   ├── SplashScreen.jsx  # Tela de carregamento
│       │   └── SpecialSlide.jsx  # Slides especiais (capa/metadados)
│       └── assets/             # Imagens (logo, etc.)
│
├── backend/                    # Motor de dados (Python)
│   ├── main.py                 # Entry point IPC (stdin/stdout JSON)
│   ├── loader.py               # Leitura da planilha dados.xlsm
│   ├── refresher.py            # Refresh das conexões Excel (xlwings)
│   ├── exporter.py             # Geração do PPTX final (merge de slides)
│   ├── filters.py              # Lógica de filtragem de dados
│   ├── paths.py                # Resolução de caminhos (dev vs produção)
│   ├── preview.py              # Conversão PPTX/PDF → imagem para preview
│   ├── renderers/
│   │   ├── base.py             # Classe base de renderers
│   │   ├── pptx_renderer.py   # Renderizador PowerPoint
│   │   └── pdf_renderer.py    # Renderizador PDF (via COM do PowerPoint)
│   ├── reports/
│   │   └── relatorio_ue.py    # Gerador da ficha por UE (ReportLab)
│   └── slides/                 # Geradores de slides (um por slide)
│       ├── base.py             # Classe base SlideGenerator
│       ├── registry.py         # Registro central de slides
│       └── slide_*.py          # 17 arquivos, um por tipo de slide
│
├── templates/                  # Templates PowerPoint (.pptx)
│   └── template_*.pptx        # Um template por slide (17 templates)
│
├── output/                     # Arquivos temporários gerados em runtime
├── build/                      # Assets de build (icon.ico)
├── scripts/
│   ├── build-backend.js        # Script PyInstaller
│   └── patch-icon.js           # Embute ícone no .exe
└── release/                    # App empacotado pronto para distribuição
```

---

## Build e distribuição

O AutoDeck é distribuído como um instalador Windows (.exe). O processo de build completo é:

```
npm run build
```

Esse comando executa sequencialmente:

1. **`build:frontend`** — compila o React com Vite → `dist/frontend/`
2. **`build:backend`** — empacota o Python com PyInstaller → `dist/backend/backend.exe`
3. **`electron-builder --win --dir`** — monta o app Electron → `release/win-unpacked/`
4. **`build:icon`** — embute o ícone customizado no executável
5. **`build:installer`** — gera o instalador NSIS → `release/AutoDeck Setup.exe`

O instalador final é per-user (não requer admin), cria atalhos na área de trabalho e menu iniciar, e inclui todos os recursos necessários (frontend compilado, backend Python empacotado, templates, planilha de dados, tutorial).

### Em produção

Quando instalado, a estrutura interna fica:

```
AutoDeck/
├── AutoDeck.exe                # Executável principal (Electron)
└── resources/
    ├── frontend/               # React compilado
    ├── backend/
    │   └── backend.exe         # Python empacotado (PyInstaller)
    ├── templates/              # Templates PowerPoint
    ├── dados.xlsm              # Planilha de dados
    ├── tutorial.mp4            # Vídeo tutorial
    └── icon.ico                # Ícone do app
```

O Electron detecta automaticamente se está rodando em modo desenvolvimento ou produção e ajusta os caminhos de acordo.

---

## Pré-requisitos para desenvolvimento

### Node.js

- Node.js 18+ (recomendado: 20 LTS)
- npm (vem com o Node.js)

### Python

- Python 3.10+
- Dependências: `pip install -r requirements.txt`
  - openpyxl, pandas, python-pptx, PyMuPDF, reportlab, xlwings

### Outros

- **Microsoft Excel** (necessário para o refresh de dados e para exportação em PDF)
- **Windows 10/11** (a aplicação usa componentes COM do Windows)

---

## Como rodar em desenvolvimento

1. **Instalar dependências Node.js**:

```bash
npm install
```

2. **Instalar dependências Python** (recomendado: usar virtualenv):

```bash
pip install -r requirements.txt
```

3. **Garantir que `dados.xlsm` existe** na raiz do projeto.

4. **Iniciar em modo dev**:

```bash
npm run dev
```

Esse comando inicia o Vite (servidor de desenvolvimento React na porta 5173) e o Electron simultaneamente. O Electron aguarda o Vite estar pronto antes de abrir a janela.

O Python é iniciado automaticamente pelo Electron como processo filho.

---

## Resumo rápido para o vídeo

> **AutoDeck** é um gerador de apresentações para a EMBRAPII. Ele lê uma planilha com todos os dados institucionais, permite filtrar por período, estado, contrato, tipo de empresa e dezenas de outros critérios, e gera automaticamente apresentações PowerPoint e relatórios PDF com slides preenchidos, gráficos e indicadores atualizados. A interface permite visualizar cada slide antes de exportar, personalizar quais slides incluir, e apresentar diretamente no app. Tudo isso em uma aplicação desktop Windows que funciona offline, sem depender de servidores externos.
