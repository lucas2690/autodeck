import { useStore } from "../store";
import { APRESENTACOES, FORMATOS } from "../config/apresentacoes";
import logo from "../assets/AutoDeck.png";

function formatRefreshTimestamp(date) {
  if (!date) return { short: "—", full: "Nenhum refresh realizado" };
  const pad = (n) => String(n).padStart(2, "0");
  const short = `${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
  const full = date.toLocaleDateString("pt-BR", {
    weekday: "long",
    day: "2-digit",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
  return { short, full };
}

export default function TopBar() {
  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const setApresentacao = useStore((s) => s.setApresentacao);
  const refresh = useStore((s) => s.refresh);
  const loading = useStore((s) => s.loading);
  const openPresentation = useStore((s) => s.openPresentation);
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const lastRefreshAt = useStore((s) => s.lastRefreshAt);

  const { short: ts, full: tsFull } = formatRefreshTimestamp(lastRefreshAt);

  const apresentacaoFormato = useStore((s) => s.apresentacaoFormato);
  const generatePptx = useStore((s) => s.generatePptx);
  const generatePdf = useStore((s) => s.generatePdf);
  const openTutorial = useStore((s) => s.openTutorial);

  const handleApresentacao = (e) => {
    const ap = APRESENTACOES.find((a) => a.id === e.target.value);
    if (ap) setApresentacao(ap.id, ap.slides_default, ap.formato);
  };

  const handleExport = () => {
    if (apresentacaoFormato === "pdf") generatePdf();
    else generatePptx();
  };

  return (
    <header
      style={{
        height: 48,
        display: "flex",
        alignItems: "center",
        padding: "0 20px",
        background: "var(--surface)",
        borderBottom: "1px solid var(--border)",
        flexShrink: 0,
      }}
    >
      {/* Brand */}
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <img
          src={logo}
          alt="AutoDeck"
          style={{ width: 24, height: 24, borderRadius: 6, objectFit: "contain" }}
        />
        <div style={{ display: "flex", flexDirection: "column", lineHeight: 1 }}>
          <span
            style={{
              fontFamily: "var(--font-display)",
              fontSize: 16,
              color: "var(--text)",
              letterSpacing: -0.3,
            }}
          >
            AutoDeck
          </span>
          <span
            style={{
              fontSize: 8,
              fontWeight: 700,
              textTransform: "uppercase",
              letterSpacing: 1.5,
              color: "var(--text-muted)",
              opacity: 0.6,
            }}
          >
            EMBRAPII
          </span>
        </div>
      </div>

      <div style={{ flex: 1 }} />

      {/* Controls */}
      <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
        <div
          title={tsFull}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 6,
            userSelect: "none",
          }}
        >
          <span
            style={{
              fontSize: 10,
              fontWeight: 600,
              textTransform: "uppercase",
              letterSpacing: 0.8,
              color: "var(--text-muted)",
              opacity: 0.5,
            }}
          >
            Atualizado em
          </span>
          <span
            style={{
              fontSize: 10,
              color: "var(--text-muted)",
              fontFamily: "var(--font-mono)",
              fontWeight: 500,
              letterSpacing: -0.2,
            }}
          >
            {ts}
          </span>
        </div>

        <div style={{ width: 1, height: 16, background: "var(--border)", margin: "0 4px" }} />

        <select
          value={apresentacaoId}
          onChange={handleApresentacao}
          style={{
            padding: "5px 10px",
            borderRadius: "var(--radius-sm)",
            border: "1px solid var(--border)",
            background: "var(--surface)",
            color: "var(--text)",
            fontSize: 12,
            fontFamily: "var(--font-body)",
            fontWeight: 500,
            cursor: "pointer",
          }}
        >
          {APRESENTACOES.map((ap) => (
            <option key={ap.id} value={ap.id}>
              {ap.nome} ({FORMATOS[ap.formato]?.label ?? ap.formato})
            </option>
          ))}
        </select>

        <button
          onClick={openPresentation}
          disabled={slidesAtivos.length === 0}
          title="Modo Apresentação (F5)"
          style={{
            display: "flex",
            alignItems: "center",
            gap: 5,
            padding: "5px 10px",
            borderRadius: "var(--radius-sm)",
            border: "1px solid var(--border)",
            background: "var(--accent)",
            fontSize: 12,
            fontWeight: 600,
            cursor: slidesAtivos.length === 0 ? "default" : "pointer",
            fontFamily: "var(--font-body)",
            color: "#fff",
            opacity: slidesAtivos.length === 0 ? 0.5 : 1,
          }}
        >
          <svg
            width="12"
            height="12"
            viewBox="0 0 24 24"
            fill="currentColor"
            stroke="none"
          >
            <polygon points="5 3 19 12 5 21 5 3" />
          </svg>
          Apresentar
        </button>

        <button
          onClick={refresh}
          disabled={loading}
          title="Atualizar dados"
          style={{
            width: 30,
            height: 30,
            borderRadius: "var(--radius-sm)",
            border: "1px solid var(--border)",
            background: "var(--surface)",
            display: "grid",
            placeItems: "center",
            cursor: loading ? "default" : "pointer",
            color: "var(--text-muted)",
            opacity: loading ? 0.5 : 1,
          }}
        >
          <svg
            className={loading ? "spin" : ""}
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <polyline points="23 4 23 10 17 10" />
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
          </svg>
        </button>

        <button
          onClick={openTutorial}
          title="Tutorial"
          style={{
            width: 30,
            height: 30,
            borderRadius: "var(--radius-sm)",
            border: "1px solid var(--border)",
            background: "var(--surface)",
            display: "grid",
            placeItems: "center",
            cursor: "pointer",
            color: "var(--text-muted)",
          }}
        >
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <circle cx="12" cy="12" r="10" />
            <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" />
            <line x1="12" y1="17" x2="12.01" y2="17" />
          </svg>
        </button>
      </div>
    </header>
  );
}
