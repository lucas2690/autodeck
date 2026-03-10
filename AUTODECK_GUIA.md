# AutoDeck — Guia de Implementação

> Gerador de Apresentações EMBRAPII · Electron + React + Python  
> Este documento cobre a estrutura funcional base, sem slides implementados.

---

## Visão Geral da Arquitetura

```
Electron (shell)
  └── React (UI — Vite)
        └── IPC (stdin/stdout JSON)
              └── Python (leitura dados.xlsm + geração .pptx)
```

**Fluxo principal:**  
1. Electron abre a janela e inicializa o processo Python em background  
2. React envia comandos via `window.autodeck.call({ action: "..." })`  
3. Python lê `dados.xlsm`, computa, retorna JSON  
4. React renderiza preview e aciona exportação

---

## Estrutura de Pastas

```
autodeck/
├── electron/
│   ├── main.js           # Processo principal, spawn do Python
│   └── preload.js        # Bridge contextIsolation
│
├── frontend/             # App React (Vite)
│   ├── index.html
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── store.js           # Zustand — estado global
│       ├── api.js             # Chamadas ao Python via IPC
│       ├── config/
│       │   ├── slides.js      # Registro de slides disponíveis
│       │   └── apresentacoes.js  # Composições de slides
│       └── components/
│           ├── TopBar.jsx
│           ├── LeftPanel.jsx   # Filtros + lista de slides
│           ├── CenterPanel.jsx # Preview + filmstrip
│           ├── RightPanel.jsx  # Resumo de dados
│           └── slides/         # Um arquivo por slide (adicionados depois)
│
├── backend/
│   ├── main.py           # IPC entry point
│   ├── loader.py         # Lê dados.xlsm
│   ├── refresher.py      # Refresh das conexões da planilha
│   ├── exporter.py       # Geração do .pptx final
│   └── slides/
│       ├── base.py       # Classe base SlideGenerator
│       └── registry.py   # Registro central de slides
│
├── templates/            # Arquivos .pptx base (editados no PowerPoint)
├── output/               # Gerado em runtime
│   ├── apresentacoes/
│   └── dados_slides/
├── dados.xlsm            # Fonte de dados
└── package.json
```

---

## Passo 1 — Configurar o Projeto Node/Electron

```bash
mkdir autodeck && cd autodeck
npm init -y
npm install --save-dev electron vite @vitejs/plugin-react
npm install react react-dom zustand
```

**`package.json`** — adicionar scripts:
```json
{
  "main": "electron/main.js",
  "scripts": {
    "dev":   "concurrently \"vite frontend\" \"electron .\"",
    "build": "vite build frontend && electron-builder"
  }
}
```

**`frontend/vite.config.js`:**
```js
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  root: "frontend",
  build: { outDir: "../dist/frontend" },
});
```

---

## Passo 2 — Electron: Processo Principal

**`electron/main.js`:**
```js
const { app, BrowserWindow, ipcMain, dialog } = require("electron");
const { spawn } = require("child_process");
const path = require("path");

let pyProcess = null;
const pending = {};
let msgId = 0;

function startPython() {
  pyProcess = spawn("python", [path.join(__dirname, "../backend/main.py")], {
    stdio: ["pipe", "pipe", "pipe"],
  });

  // Recebe respostas do Python (JSON por linha)
  pyProcess.stdout.on("data", (raw) => {
    raw.toString().trim().split("\n").forEach((line) => {
      try {
        const { _id, ...result } = JSON.parse(line);
        if (pending[_id]) { pending[_id](result); delete pending[_id]; }
      } catch {}
    });
  });

  pyProcess.stderr.on("data", (d) => console.error("[Python]", d.toString()));
}

function callPython(cmd) {
  return new Promise((resolve) => {
    const id = ++msgId;
    pending[id] = resolve;
    pyProcess.stdin.write(JSON.stringify({ ...cmd, _id: id }) + "\n");
  });
}

app.whenReady().then(() => {
  startPython();

  const win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1200,
    titleBarStyle: "hiddenInset", // macOS — remover se Windows
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  // Em dev aponta pro Vite; em produção carrega o build
  const isDev = !app.isPackaged;
  isDev
    ? win.loadURL("http://localhost:5173")
    : win.loadFile(path.join(__dirname, "../dist/frontend/index.html"));
});

// Handler IPC: qualquer chamada ao Python
ipcMain.handle("py:call", (_, cmd) => callPython(cmd));

// Handler IPC: dialog de salvar arquivo
ipcMain.handle("dialog:save", (_, opts) =>
  dialog.showSaveDialog(opts).then((r) => r.filePath ?? null)
);

app.on("window-all-closed", () => {
  pyProcess?.kill();
  if (process.platform !== "darwin") app.quit();
});
```

**`electron/preload.js`:**
```js
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("autodeck", {
  call:       (cmd)  => ipcRenderer.invoke("py:call", cmd),
  saveDialog: (opts) => ipcRenderer.invoke("dialog:save", opts),
});
```

---

## Passo 3 — Backend Python Base

```bash
pip install openpyxl pandas python-pptx xlwings
```

**`backend/loader.py`:**
```python
import pandas as pd
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "dados.xlsm"

SHEETS = {
    "ue":       "ue_unidades_embrapii",
    "equipe":   "ue_equipe",
    "contratos":"ue_contratos_aditivos",
    "empresas": "ue_projetos_empresas",
    "projetos": "ue_portfolio_projetos",
}

def load_all() -> dict[str, pd.DataFrame]:
    return {
        key: pd.read_excel(DATA_FILE, sheet_name=sheet, engine="openpyxl")
        for key, sheet in SHEETS.items()
    }
```

**`backend/refresher.py`:**
```python
import xlwings as xw
from pathlib import Path

DATA_FILE = str(Path(__file__).parent.parent / "dados.xlsm")

def refresh():
    """
    Abre a planilha no Excel, executa RefreshAll nas conexões de dados
    e salva. Requer Excel instalado (Windows ou macOS).
    """
    with xw.App(visible=False) as app:
        wb = app.books.open(DATA_FILE)
        wb.api.RefreshAll()
        wb.save()
        wb.close()
```

**`backend/slides/base.py`:**
```python
from abc import ABC, abstractmethod
import pandas as pd
from pathlib import Path
from pptx import Presentation

TEMPLATES_DIR = Path(__file__).parent.parent.parent / "templates"
OUTPUT_DIR    = Path(__file__).parent.parent.parent / "output"

class SlideGenerator(ABC):
    id:            str = ""
    nome:          str = ""
    template_file: str = ""
    tem_grafico:   bool = False

    def __init__(self, data: dict, filtros: dict):
        self.data    = data
        self.filtros = filtros
        self._cache  = None

    # ── Dado computado (com cache) ─────────────────────────────────────────────
    def compute(self) -> dict:
        if self._cache is None:
            self._cache = self._compute()
        return self._cache

    @abstractmethod
    def _compute(self) -> dict:
        """Retorna dict { shape_name: valor_str } para preencher o template."""
        ...

    # ── Filtros padrão ─────────────────────────────────────────────────────────
    def _apply_filtros(self, df: pd.DataFrame, col_uf="ue_uf") -> pd.DataFrame:
        uf      = self.filtros.get("uf")
        periodo = self.filtros.get("periodo")
        if uf and uf != "Todos" and col_uf in df.columns:
            df = df[df[col_uf] == uf]
        if periodo and periodo != "Todos":
            for col in ["dt_contrato", "data_assinatura_plano_acao"]:
                if col in df.columns:
                    df = df[pd.to_datetime(df[col], errors="coerce").dt.year.astype(str) == str(periodo)]
                    break
        return df

    # ── Exportação PPTX ────────────────────────────────────────────────────────
    def generate_pptx(self, output_path: str) -> str:
        tpl = TEMPLATES_DIR / self.template_file
        if not tpl.exists():
            raise FileNotFoundError(f"Template não encontrado: {tpl}")
        prs   = Presentation(str(tpl))
        slide = prs.slides[0]
        self._fill_placeholders(slide, self.compute())
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def _fill_placeholders(self, slide, valores: dict):
        """
        Preenche shapes pelo nome (shape.name == chave do dict).
        Preserva formatação original — substitui apenas o texto.
        """
        for shape in slide.shapes:
            if shape.name not in valores or not shape.has_text_frame:
                continue
            val = str(valores[shape.name])
            tf  = shape.text_frame
            for para in tf.paragraphs:
                if para.runs:
                    para.runs[0].text = val
                    for run in para.runs[1:]:
                        run.text = ""
                else:
                    para.text = val

    # ── Exportação Excel ───────────────────────────────────────────────────────
    def export_excel(self, output_path: str) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([self.compute()]).to_excel(output_path, index=False)
        return output_path

    def to_dict(self) -> dict:
        return {
            "id": self.id, "nome": self.nome,
            "template_file": self.template_file,
            "tem_grafico": self.tem_grafico,
        }
```

**`backend/slides/registry.py`:**
```python
# Slides são registrados aqui à medida que são criados.
# Exemplo futuro:
#   from .slide_numeros_gerais import SlideNumerosGerais
#   REGISTRY = { SlideNumerosGerais.id: SlideNumerosGerais, ... }

REGISTRY: dict = {}

def get_slide(slide_id: str, data: dict, filtros: dict):
    if slide_id not in REGISTRY:
        raise ValueError(f"Slide '{slide_id}' não registrado.")
    return REGISTRY[slide_id](data, filtros)
```

**`backend/exporter.py`:**
```python
from pptx import Presentation
from pptx.util import Inches
from pathlib import Path
import tempfile, os
from loader import load_all
from slides.registry import get_slide

def generate_presentation(slide_ids: list, filtros: dict, output_path: str) -> str:
    data   = load_all()
    merged = Presentation()
    merged.slide_width  = Inches(13.33)
    merged.slide_height = Inches(7.5)

    with tempfile.TemporaryDirectory() as tmp:
        for i, sid in enumerate(slide_ids):
            gen      = get_slide(sid, data, filtros)
            tmp_path = os.path.join(tmp, f"{i:02d}_{sid}.pptx")
            gen.generate_pptx(tmp_path)

            src = Presentation(tmp_path)
            for src_slide in src.slides:
                layout    = merged.slide_layouts[6]  # Blank
                new_slide = merged.slides.add_slide(layout)
                for shape in src_slide.shapes:
                    new_slide.shapes._spTree.insert(2, shape.element)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    merged.save(output_path)
    return output_path
```

**`backend/main.py`** — IPC entry point:
```python
import json, sys
from loader   import load_all
from refresher import refresh
from exporter  import generate_presentation
from slides.registry import REGISTRY, get_slide

def handle(cmd: dict) -> dict:
    action = cmd.get("action")

    if action == "ping":
        return {"status": "ok"}

    elif action == "refresh":
        refresh()
        return {"status": "ok"}

    elif action == "get_summary":
        data = load_all()
        proj = data["projetos"]
        ue   = data["ue"]
        emp  = data["empresas"]
        eq   = data["equipe"]
        return {
            "total_ues":             int(len(ue)),
            "ues_ativas":            int((ue["status_credenciamento"] == "Ativo").sum()),
            "total_projetos":        int(len(proj)),
            "projetos_andamento":    int((proj["proj_status"] == "Em andamento").sum()),
            "projetos_concluidos":   int((proj["proj_status"] == "Concluído").sum()),
            "total_empresas":        int(emp["fk_cod_empresa"].nunique()),
            "total_equipe":          int(eq["co_pessoa"].nunique()),
            "investimento_total":    float(proj["vlr_nominal_total"].sum()),
            "investimento_embrapii": float(proj["vlr_nominal_embrapii"].sum()),
            "investimento_empresas": float(proj["vlr_nominal_empresa"].sum()),
            "investimento_ue":       float(proj["vlr_nominal_ue"].sum()),
        }

    elif action == "list_slides":
        return {"slides": list(REGISTRY.keys())}

    elif action == "generate_pptx":
        path = generate_presentation(
            slide_ids=cmd["slides"],
            filtros=cmd["filtros"],
            output_path=cmd["output_path"],
        )
        return {"path": path}

    elif action == "export_slide_excel":
        data = load_all()
        gen  = get_slide(cmd["slide_id"], data, cmd["filtros"])
        path = gen.export_excel(cmd["output_path"])
        return {"path": path}

    return {"error": f"Ação desconhecida: {action}"}

# Loop IPC — stdin/stdout JSON lines
if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try:
            result = handle(json.loads(line))
        except Exception as e:
            result = {"error": str(e)}
        print(json.dumps(result, ensure_ascii=False), flush=True)
```

---

## Passo 4 — Frontend React Base

### `frontend/src/api.js`
```js
// Abstrai todas as chamadas ao Python
const call = (action, params = {}) =>
  window.autodeck.call({ action, ...params });

export const api = {
  ping:              ()             => call("ping"),
  refresh:           ()             => call("refresh"),
  getSummary:        ()             => call("get_summary"),
  listSlides:        ()             => call("list_slides"),
  generatePptx:      (p)           => call("generate_pptx", p),
  exportSlideExcel:  (p)           => call("export_slide_excel", p),
  saveDialog:        (opts)        => window.autodeck.saveDialog(opts),
};
```

### `frontend/src/store.js`
```js
import { create } from "zustand";
import { api } from "./api";

export const useStore = create((set, get) => ({
  // Estado dos dados
  summary:    null,
  loading:    false,
  dataReady:  false,
  error:      null,

  // Apresentação
  apresentacaoId: "geral",
  slidesAtivos:   [],      // ids dos slides incluídos
  slideAtual:     null,

  // Filtros
  filtros: {
    periodo:   "Todos",
    uf:        "Todos",
    tipo_inst: "Todos",
    status:    "Todos",
  },

  // ── Actions ────────────────────────────────────────────────────────────────

  setFiltro: (key, value) =>
    set((s) => ({ filtros: { ...s.filtros, [key]: value } })),

  resetFiltros: () =>
    set({ filtros: { periodo: "Todos", uf: "Todos", tipo_inst: "Todos", status: "Todos" } }),

  setSlideAtual: (id) => set({ slideAtual: id }),

  toggleSlide: (id) =>
    set((s) => ({
      slidesAtivos: s.slidesAtivos.includes(id)
        ? s.slidesAtivos.filter((x) => x !== id)
        : [...s.slidesAtivos, id],
    })),

  setApresentacao: (id, slidesDefault) =>
    set({ apresentacaoId: id, slidesAtivos: slidesDefault, slideAtual: slidesDefault[0] ?? null }),

  // ── Async ──────────────────────────────────────────────────────────────────

  loadSummary: async () => {
    set({ loading: true, error: null });
    try {
      const summary = await api.getSummary();
      set({ summary, dataReady: true });
    } catch (e) {
      set({ error: e.message });
    } finally {
      set({ loading: false });
    }
  },

  refresh: async () => {
    set({ loading: true, error: null });
    try {
      await api.refresh();
      await get().loadSummary();
    } catch (e) {
      set({ error: e.message });
    } finally {
      set({ loading: false });
    }
  },

  generatePptx: async () => {
    const { slidesAtivos, filtros } = get();
    const outputPath = await api.saveDialog({
      defaultPath: "apresentacao_embrapii.pptx",
      filters: [{ name: "PowerPoint", extensions: ["pptx"] }],
    });
    if (!outputPath) return;
    await api.generatePptx({ slides: slidesAtivos, filtros, output_path: outputPath });
  },

  exportSlideExcel: async (slideId) => {
    const { filtros } = get();
    const outputPath = await api.saveDialog({
      defaultPath: `dados_${slideId}.xlsx`,
      filters: [{ name: "Excel", extensions: ["xlsx"] }],
    });
    if (!outputPath) return;
    await api.exportSlideExcel({ slide_id: slideId, filtros, output_path: outputPath });
  },
}));
```

### `frontend/src/config/slides.js`
```js
// Registro central de slides disponíveis no frontend.
// Adicione um objeto aqui para cada novo slide criado no backend.

export const SLIDES = [
  // Exemplo — descomentar quando o slide estiver implementado:
  // {
  //   id:            "numeros_gerais",
  //   nome:          "Números Gerais",
  //   descricao:     "KPIs principais da rede",
  //   icone:         "BarChart2",     // nome do ícone lucide-react
  //   grupo:         "Visão Geral",
  //   template_file: "template_numeros_gerais.pptx",
  //   tem_grafico:   false,
  // },
];

export const GRUPOS = [...new Set(SLIDES.map((s) => s.grupo))];
```

### `frontend/src/config/apresentacoes.js`
```js
export const APRESENTACOES = [
  {
    id:             "geral",
    nome:           "Apresentação Geral",
    descricao:      "Visão completa com todos os indicadores",
    slides_default: [], // preencher com ids quando slides existirem
  },
  {
    id:             "financeira",
    nome:           "Relatório Financeiro",
    descricao:      "Foco em investimentos e valores",
    slides_default: [],
  },
  {
    id:             "tecnica",
    nome:           "Relatório Técnico",
    descricao:      "Projetos, TRL e maturidade tecnológica",
    slides_default: [],
  },
];
```

---

## Passo 5 — Layout e Componentes React

O layout é dividido em 3 colunas fixas dentro de uma tela cheia:

```
┌──────────────────────────────────────────────────────────┐
│ TopBar — logo · seletor de apresentação · refresh · gerar│
├──────────────┬────────────────────────────┬──────────────┤
│  LeftPanel   │      CenterPanel           │  RightPanel  │
│  240px       │      flex: 1               │  220px       │
│              │                            │              │
│  [tabs]      │  nav de slides             │  Resumo      │
│  Filtros     │  ┌──────────────────────┐  │  de dados    │
│  ───────     │  │   PREVIEW do slide   │  │  por filtro  │
│  Slides      │  │   (aspecto 16/9)     │  │              │
│  (lista      │  └──────────────────────┘  │              │
│  checkável)  │  filmstrip (thumbnails)    │              │
└──────────────┴────────────────────────────┴──────────────┘
```

**Paleta e tipografia (light theme):**

```css
:root {
  --bg:         #F8F7F4;   /* fundo quente off-white */
  --surface:    #FFFFFF;
  --border:     #E8E5E0;
  --text:       #1A1916;
  --text-muted: #8A8680;
  --accent:     #1B4FD8;   /* azul institucional */
  --accent-soft:#EEF2FF;
  --success:    #16A34A;
  --warning:    #D97706;
  --danger:     #DC2626;

  --font-display: 'DM Serif Display', Georgia, serif;
  --font-body:    'DM Sans', system-ui, sans-serif;
  --font-mono:    'JetBrains Mono', monospace;

  --radius-sm: 6px;
  --radius:    10px;
  --radius-lg: 16px;
  --shadow-sm: 0 1px 3px rgba(0,0,0,.06), 0 1px 2px rgba(0,0,0,.04);
  --shadow:    0 4px 16px rgba(0,0,0,.08);
}
```

**Fonte no `index.html`:**
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Serif+Display&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
```

### `App.jsx` — esqueleto
```jsx
import { useEffect } from "react";
import { useStore } from "./store";
import TopBar       from "./components/TopBar";
import LeftPanel    from "./components/LeftPanel";
import CenterPanel  from "./components/CenterPanel";
import RightPanel   from "./components/RightPanel";

export default function App() {
  const loadSummary = useStore((s) => s.loadSummary);

  useEffect(() => { loadSummary(); }, []);

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", background: "var(--bg)", fontFamily: "var(--font-body)" }}>
      <TopBar />
      <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        <LeftPanel  />
        <CenterPanel />
        <RightPanel  />
      </div>
    </div>
  );
}
```

### `TopBar.jsx` — estrutura
```jsx
import { useStore } from "../store";
import { APRESENTACOES } from "../config/apresentacoes";

export default function TopBar() {
  const { apresentacaoId, setApresentacao, refresh, generatePptx, loading, dataReady } = useStore();

  return (
    <header style={{
      height: 52, display: "flex", alignItems: "center",
      padding: "0 20px", gap: 16,
      background: "var(--surface)",
      borderBottom: "1px solid var(--border)",
      flexShrink: 0,
    }}>
      {/* Logo */}
      <div style={{ display: "flex", alignItems: "center", gap: 8, marginRight: 8 }}>
        <div style={{ width: 26, height: 26, borderRadius: 6, background: "var(--accent)", display: "grid", placeItems: "center" }}>
          <span style={{ color: "white", fontSize: 13, fontWeight: 800 }}>A</span>
        </div>
        <span style={{ fontFamily: "var(--font-display)", fontSize: 17, color: "var(--text)", letterSpacing: -0.3 }}>AutoDeck</span>
      </div>

      {/* Seletor de apresentação */}
      <nav style={{ display: "flex", gap: 2 }}>
        {APRESENTACOES.map((ap) => (
          <button key={ap.id}
            onClick={() => setApresentacao(ap.id, ap.slides_default)}
            style={{
              padding: "4px 14px", borderRadius: 20, border: "none",
              cursor: "pointer", fontSize: 12, fontWeight: 500,
              background: apresentacaoId === ap.id ? "var(--accent-soft)" : "transparent",
              color: apresentacaoId === ap.id ? "var(--accent)" : "var(--text-muted)",
              fontFamily: "var(--font-body)",
            }}>
            {ap.nome}
          </button>
        ))}
      </nav>

      {/* Spacer */}
      <div style={{ flex: 1 }} />

      {/* Status fonte */}
      <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11, color: "var(--text-muted)" }}>
        <span style={{ width: 7, height: 7, borderRadius: "50%", background: dataReady ? "var(--success)" : "var(--warning)", display: "inline-block" }} />
        dados.xlsm
      </div>

      <button onClick={refresh} disabled={loading}
        style={{ padding: "5px 14px", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)", background: "var(--surface)", fontSize: 12, cursor: "pointer", fontFamily: "var(--font-body)", color: "var(--text-muted)" }}>
        {loading ? "Carregando…" : "↻ Refresh"}
      </button>

      <button onClick={generatePptx}
        style={{ padding: "5px 16px", borderRadius: "var(--radius-sm)", border: "none", background: "var(--accent)", color: "white", fontSize: 12, fontWeight: 600, cursor: "pointer", fontFamily: "var(--font-body)" }}>
        ↓ Gerar PPTX
      </button>
    </header>
  );
}
```

### `LeftPanel.jsx` — estrutura
```jsx
import { useState } from "react";
import { useStore } from "../store";
import { SLIDES, GRUPOS } from "../config/slides";
import { FILTROS_CONFIG } from "../config/filtros"; // ver abaixo

export default function LeftPanel() {
  const [tab, setTab] = useState("slides");
  const { filtros, setFiltro, slidesAtivos, toggleSlide, slideAtual, setSlideAtual } = useStore();

  return (
    <aside style={{ width: 240, borderRight: "1px solid var(--border)", display: "flex", flexDirection: "column", background: "var(--surface)", flexShrink: 0 }}>
      
      {/* Tabs */}
      <div style={{ display: "flex", borderBottom: "1px solid var(--border)" }}>
        {["slides", "filtros"].map((t) => (
          <button key={t} onClick={() => setTab(t)}
            style={{
              flex: 1, padding: "10px 0", border: "none", background: "none",
              fontSize: 11, fontWeight: 600, textTransform: "uppercase", letterSpacing: 1,
              cursor: "pointer", fontFamily: "var(--font-body)",
              color: tab === t ? "var(--accent)" : "var(--text-muted)",
              borderBottom: `2px solid ${tab === t ? "var(--accent)" : "transparent"}`,
            }}>{t}</button>
        ))}
      </div>

      <div style={{ flex: 1, overflowY: "auto", padding: 14 }}>

        {/* TAB: Slides */}
        {tab === "slides" && (
          <>
            {SLIDES.length === 0 && (
              <p style={{ fontSize: 12, color: "var(--text-muted)", textAlign: "center", marginTop: 32, lineHeight: 1.6 }}>
                Nenhum slide registrado ainda.<br />Adicione slides em <code>config/slides.js</code>
              </p>
            )}
            {GRUPOS.map((grupo) => (
              <div key={grupo} style={{ marginBottom: 18 }}>
                <p style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", letterSpacing: 1.5, color: "var(--text-muted)", marginBottom: 6 }}>{grupo}</p>
                {SLIDES.filter((s) => s.grupo === grupo).map((slide) => {
                  const ativo = slidesAtivos.includes(slide.id);
                  const atual = slideAtual === slide.id;
                  return (
                    <div key={slide.id} onClick={() => setSlideAtual(slide.id)}
                      style={{
                        display: "flex", alignItems: "center", gap: 8, padding: "7px 10px",
                        borderRadius: "var(--radius-sm)", cursor: "pointer", marginBottom: 2,
                        background: atual ? "var(--accent-soft)" : "transparent",
                        border: `1px solid ${atual ? "var(--accent)" : "transparent"}`,
                      }}>
                      <input type="checkbox" checked={ativo}
                        onChange={(e) => { e.stopPropagation(); toggleSlide(slide.id); }}
                        style={{ accentColor: "var(--accent)", cursor: "pointer", margin: 0 }}
                      />
                      <span style={{ fontSize: 12, fontWeight: atual ? 600 : 400, color: atual ? "var(--accent)" : "var(--text)", flex: 1, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                        {slide.nome}
                      </span>
                    </div>
                  );
                })}
              </div>
            ))}
          </>
        )}

        {/* TAB: Filtros */}
        {tab === "filtros" && (
          <>
            {FILTROS_CONFIG.map((f) => (
              <div key={f.key} style={{ marginBottom: 14 }}>
                <label style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", letterSpacing: 1.5, color: "var(--text-muted)", display: "block", marginBottom: 5 }}>{f.label}</label>
                <select value={filtros[f.key]} onChange={(e) => setFiltro(f.key, e.target.value)}
                  style={{ width: "100%", padding: "7px 10px", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)", background: "var(--surface)", color: "var(--text)", fontSize: 12, fontFamily: "var(--font-body)", cursor: "pointer" }}>
                  {f.options.map((o) => <option key={o}>{o}</option>)}
                </select>
              </div>
            ))}
          </>
        )}
      </div>
    </aside>
  );
}
```

**`frontend/src/config/filtros.js`:**
```js
export const FILTROS_CONFIG = [
  {
    key: "periodo",
    label: "Período",
    options: ["Todos", "2024", "2023", "2022", "2021", "2020"],
  },
  {
    key: "uf",
    label: "Estado (UF)",
    options: ["Todos", "SP", "MG", "RJ", "RS", "PR", "SC", "PE", "CE", "DF"],
  },
  {
    key: "tipo_inst",
    label: "Tipo Instituição",
    options: ["Todos", "Universidade Federal", "Universidade Privada", "Instituto", "SENAI"],
  },
  {
    key: "status",
    label: "Status Projeto",
    options: ["Todos", "Concluído", "Em andamento", "Encerrado", "Cancelado"],
  },
];
```

### `CenterPanel.jsx` — estrutura
```jsx
import { useStore } from "../store";
import { SLIDES } from "../config/slides";

// Slides renderizados são importados aqui quando criados:
// import SlideNumerosGerais from "./slides/SlideNumerosGerais";
const SLIDE_COMPONENTS = {
  // numeros_gerais: SlideNumerosGerais,
};

export default function CenterPanel() {
  const { slidesAtivos, slideAtual, setSlideAtual, summary, filtros, exportSlideExcel } = useStore();
  const slideInfo = SLIDES.find((s) => s.id === slideAtual);
  const SlideComp = slideAtual ? SLIDE_COMPONENTS[slideAtual] : null;

  return (
    <main style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden", background: "var(--bg)" }}>

      {/* Nav de slides (tabs horizontais) */}
      <div style={{ display: "flex", borderBottom: "1px solid var(--border)", background: "var(--surface)", padding: "0 16px", overflowX: "auto", flexShrink: 0 }}>
        {SLIDES.filter((s) => slidesAtivos.includes(s.id)).map((s, i) => (
          <button key={s.id} onClick={() => setSlideAtual(s.id)}
            style={{
              padding: "10px 14px", border: "none", background: "none",
              fontSize: 12, cursor: "pointer", whiteSpace: "nowrap",
              fontFamily: "var(--font-body)", fontWeight: slideAtual === s.id ? 600 : 400,
              color: slideAtual === s.id ? "var(--accent)" : "var(--text-muted)",
              borderBottom: `2px solid ${slideAtual === s.id ? "var(--accent)" : "transparent"}`,
            }}>
            {i + 1}. {s.nome}
          </button>
        ))}
      </div>

      {/* Área principal do preview */}
      <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", padding: 32, overflow: "auto" }}>
        {!slideAtual ? (
          <div style={{ textAlign: "center", color: "var(--text-muted)" }}>
            <p style={{ fontSize: 14 }}>Selecione um slide na coluna esquerda</p>
          </div>
        ) : (
          <div style={{ width: "100%", maxWidth: 780 }}>
            
            {/* Header do slide */}
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
              <div>
                <span style={{ fontSize: 15, fontWeight: 600, color: "var(--text)" }}>{slideInfo?.nome}</span>
                <span style={{ fontSize: 12, color: "var(--text-muted)", marginLeft: 10 }}>{slideInfo?.descricao}</span>
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <button onClick={() => exportSlideExcel(slideAtual)}
                  style={{ padding: "4px 12px", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)", background: "var(--surface)", fontSize: 11, cursor: "pointer", color: "var(--text-muted)" }}>
                  ↓ Excel
                </button>
                <button style={{ padding: "4px 12px", borderRadius: "var(--radius-sm)", border: "1px solid var(--accent)", background: "var(--accent-soft)", fontSize: 11, cursor: "pointer", color: "var(--accent)", fontWeight: 600 }}>
                  ↓ Slide PPTX
                </button>
              </div>
            </div>

            {/* Preview do slide — aspecto 16:9 */}
            <div style={{
              aspectRatio: "16/9", background: "var(--surface)",
              borderRadius: "var(--radius-lg)", border: "1px solid var(--border)",
              boxShadow: "var(--shadow)", overflow: "hidden",
              display: "flex", alignItems: "center", justifyContent: "center",
            }}>
              {SlideComp
                ? <SlideComp data={summary} filtros={filtros} />
                : <p style={{ color: "var(--text-muted)", fontSize: 13 }}>Preview não disponível para este slide</p>
              }
            </div>

            {/* Template info */}
            <p style={{ marginTop: 8, fontSize: 11, color: "var(--text-muted)" }}>
              Template: <code style={{ fontFamily: "var(--font-mono)", fontSize: 10 }}>{slideInfo?.template_file}</code>
              {slideInfo?.tem_grafico && " · contém gráfico"}
            </p>
          </div>
        )}
      </div>

      {/* Filmstrip */}
      <div style={{
        display: "flex", gap: 10, padding: "10px 16px",
        borderTop: "1px solid var(--border)", background: "var(--surface)",
        overflowX: "auto", flexShrink: 0,
      }}>
        {SLIDES.filter((s) => slidesAtivos.includes(s.id)).map((s, i) => (
          <div key={s.id} onClick={() => setSlideAtual(s.id)}
            style={{
              width: 96, flexShrink: 0, cursor: "pointer",
              borderRadius: "var(--radius-sm)",
              border: `2px solid ${slideAtual === s.id ? "var(--accent)" : "var(--border)"}`,
              overflow: "hidden",
            }}>
            <div style={{ aspectRatio: "16/9", background: "var(--bg)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 2 }}>
              <span style={{ fontSize: 10, color: "var(--text-muted)", textAlign: "center", padding: "0 4px", lineHeight: 1.3 }}>{s.nome}</span>
            </div>
            <div style={{
              padding: "2px 0", textAlign: "center",
              background: slideAtual === s.id ? "var(--accent)" : "transparent",
              fontSize: 9, fontWeight: 600,
              color: slideAtual === s.id ? "white" : "var(--text-muted)",
            }}>{i + 1}</div>
          </div>
        ))}
      </div>
    </main>
  );
}
```

### `RightPanel.jsx` — estrutura
```jsx
import { useStore } from "../store";

const fmt = (n) =>
  n >= 1e9 ? `R$ ${(n / 1e9).toFixed(1)}B`
  : n >= 1e6 ? `R$ ${(n / 1e6).toFixed(0)}M`
  : n?.toLocaleString("pt-BR") ?? "—";

export default function RightPanel() {
  const { summary, filtros, slidesAtivos, generatePptx } = useStore();
  const s = summary;

  const items = s ? [
    { label: "UEs Ativas",         value: s.ues_ativas,            cor: "var(--accent)" },
    { label: "Total Projetos",     value: s.total_projetos?.toLocaleString("pt-BR"), cor: "var(--text)" },
    { label: "Em Andamento",       value: s.projetos_andamento?.toLocaleString("pt-BR"), cor: "var(--warning)" },
    { label: "Concluídos",         value: s.projetos_concluidos?.toLocaleString("pt-BR"), cor: "var(--success)" },
    { label: "Empresas",           value: s.total_empresas?.toLocaleString("pt-BR"), cor: "var(--text)" },
    { label: "Pesquisadores",      value: s.total_equipe?.toLocaleString("pt-BR"), cor: "var(--text)" },
    { label: "Investimento Total", value: fmt(s.investimento_total), cor: "var(--accent)" },
    { label: "EMBRAPII",           value: fmt(s.investimento_embrapii), cor: "var(--accent)" },
    { label: "Empresas (R$)",      value: fmt(s.investimento_empresas), cor: "var(--success)" },
  ] : [];

  return (
    <aside style={{ width: 220, borderLeft: "1px solid var(--border)", background: "var(--surface)", display: "flex", flexDirection: "column", flexShrink: 0 }}>
      
      <div style={{ padding: "14px 14px 10px", borderBottom: "1px solid var(--border)" }}>
        <p style={{ fontSize: 10, fontWeight: 700, textTransform: "uppercase", letterSpacing: 1.5, color: "var(--text-muted)", margin: 0 }}>Resumo</p>
        <p style={{ fontSize: 11, color: "var(--text-muted)", margin: "3px 0 0" }}>
          {filtros.uf !== "Todos" ? filtros.uf : "Brasil"} · {filtros.periodo !== "Todos" ? filtros.periodo : "Todos os anos"}
        </p>
      </div>

      <div style={{ flex: 1, overflowY: "auto", padding: 10, display: "flex", flexDirection: "column", gap: 5 }}>
        {!s && (
          <p style={{ fontSize: 12, color: "var(--text-muted)", textAlign: "center", marginTop: 24 }}>Carregando dados…</p>
        )}
        {items.map((item, i) => (
          <div key={i} style={{ padding: "8px 10px", borderRadius: "var(--radius-sm)", background: "var(--bg)", borderLeft: `3px solid ${item.cor}` }}>
            <div style={{ fontSize: 14, fontWeight: 700, color: item.cor, fontFamily: "var(--font-mono)" }}>{item.value}</div>
            <div style={{ fontSize: 10, color: "var(--text-muted)", marginTop: 1 }}>{item.label}</div>
          </div>
        ))}
      </div>

      <div style={{ padding: 12, borderTop: "1px solid var(--border)" }}>
        <div style={{ fontSize: 10, color: "var(--text-muted)", marginBottom: 8 }}>
          <strong>{slidesAtivos.length}</strong> slide(s) selecionado(s)
        </div>
        <button onClick={generatePptx}
          style={{ width: "100%", padding: "9px 0", borderRadius: "var(--radius-sm)", border: "none", background: "var(--accent)", color: "white", fontWeight: 700, fontSize: 12, cursor: "pointer", fontFamily: "var(--font-body)" }}>
          ↓ Exportar Apresentação
        </button>
      </div>
    </aside>
  );
}
```

---

## Passo 6 — Como Adicionar um Slide

Com a estrutura acima pronta, cada novo slide segue este checklist de 4 itens:

**1. Template PowerPoint**  
Criar o slide em `templates/template_meu_slide.pptx`.  
Nomear cada shape com a chave exata que o Python vai preencher (ex: `total_projetos`).

**2. Backend — `backend/slides/slide_meu_slide.py`**  
Herdar de `SlideGenerator`, implementar `_compute()` retornando `{ "shape_name": "valor" }`.

**3. Backend — registrar em `backend/slides/registry.py`**  
```python
from .slide_meu_slide import SlideMeuSlide
REGISTRY = { ..., SlideMeuSlide.id: SlideMeuSlide }
```

**4. Frontend — adicionar em `frontend/src/config/slides.js`**  
Criar objeto com `id`, `nome`, `grupo`, `template_file`.  
Criar componente React de preview em `frontend/src/components/slides/SlideMeuSlide.jsx`.  
Importar e registrar em `SLIDE_COMPONENTS` dentro do `CenterPanel.jsx`.

---

## Checklist de Inicialização

- [ ] `npm install` na raiz
- [ ] `pip install openpyxl pandas python-pptx xlwings` no ambiente Python
- [ ] `dados.xlsm` na raiz do projeto
- [ ] `npm run dev` — Vite sobe na porta 5173, Electron abre a janela
- [ ] Botão **Refresh** → Python executa `xlwings.RefreshAll()` e carrega os dados
- [ ] Painel direito exibe os totais vindos do Python
- [ ] Botão **Gerar PPTX** → abre dialog de salvar (sem slides ainda, gera arquivo vazio)
- [ ] Adicionar primeiro slide seguindo o Passo 6
