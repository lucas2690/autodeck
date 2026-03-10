import { useStore } from "../store";
import { APRESENTACOES } from "../config/apresentacoes";
import { FILTROS_CONFIG } from "../config/filtros";
import embrapiiLogo from "../assets/embrapii.png";

const BLUE = "#1b4fd8";

const FILTER_LABELS = Object.fromEntries(
  FILTROS_CONFIG.filter((f) => f.key).map((f) => [f.key, f.label])
);

function CoverSlide() {
  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const ap = APRESENTACOES.find((a) => a.id === apresentacaoId);
  const now = new Date();
  const mes = now.toLocaleDateString("pt-BR", { month: "long" });
  const ano = now.getFullYear();

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: BLUE,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 0,
        fontFamily: "var(--font-body)",
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: "-20%",
          right: "-10%",
          width: "50%",
          height: "80%",
          borderRadius: "50%",
          background: "rgba(255,255,255,0.03)",
          pointerEvents: "none",
        }}
      />

      <img
        src={embrapiiLogo}
        alt="EMBRAPII"
        style={{
          width: "22%",
          maxWidth: 280,
          objectFit: "contain",
          marginBottom: "4%",
          filter: "drop-shadow(0 2px 8px rgba(0,0,0,0.15))",
        }}
      />

      <h1
        style={{
          color: "#ffffff",
          fontSize: "clamp(18px, 3vw, 42px)",
          fontWeight: 700,
          letterSpacing: -0.5,
          textAlign: "center",
          margin: 0,
          padding: "0 8%",
          lineHeight: 1.2,
        }}
      >
        {ap?.nome ?? "Apresentação"}
      </h1>

      {ap?.descricao && (
        <p
          style={{
            color: "rgba(255,255,255,0.7)",
            fontSize: "clamp(10px, 1.4vw, 18px)",
            fontWeight: 400,
            textAlign: "center",
            marginTop: "1.5%",
            padding: "0 12%",
            lineHeight: 1.4,
          }}
        >
          {ap.descricao}
        </p>
      )}

      <p
        style={{
          position: "absolute",
          bottom: "5%",
          color: "rgba(255,255,255,0.45)",
          fontSize: "clamp(8px, 1vw, 13px)",
          fontWeight: 500,
          textTransform: "capitalize",
          letterSpacing: 0.5,
        }}
      >
        {mes} {ano}
      </p>
    </div>
  );
}

function CoverThumb() {
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: BLUE,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        overflow: "hidden",
      }}
    >
      <img
        src={embrapiiLogo}
        alt=""
        style={{ width: "50%", objectFit: "contain", opacity: 0.9 }}
      />
    </div>
  );
}

const ClipboardIcon = ({ size = 24, color = BLUE }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 24 24"
    fill="none"
    stroke={color}
    strokeWidth="1.5"
    strokeLinecap="round"
    strokeLinejoin="round"
  >
    <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" />
    <rect x="8" y="2" width="8" height="4" rx="1" ry="1" />
    <line x1="9" y1="12" x2="15" y2="12" />
    <line x1="9" y1="16" x2="13" y2="16" />
  </svg>
);

function MetadataSlide() {
  const filtros = useStore((s) => s.filtros);
  const lastRefreshAt = useStore((s) => s.lastRefreshAt);
  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const ap = APRESENTACOES.find((a) => a.id === apresentacaoId);

  const activeFiltros = Object.entries(filtros).filter(
    ([, v]) => v && v !== "Todos"
  );

  const refreshDate = lastRefreshAt
    ? lastRefreshAt.toLocaleDateString("pt-BR", {
        day: "2-digit",
        month: "long",
        year: "numeric",
      })
    : "—";

  const refreshTime = lastRefreshAt
    ? lastRefreshAt.toLocaleTimeString("pt-BR", {
        hour: "2-digit",
        minute: "2-digit",
      })
    : "";

  const now = new Date();
  const geradoEm = `${now.toLocaleDateString("pt-BR")} às ${now.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}`;

  const totalSlides = slidesAtivos.filter(
    (id) => !id.startsWith("__")
  ).length;

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "#f8f7f4",
        display: "flex",
        fontFamily: "var(--font-body)",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Barra lateral azul */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          bottom: 0,
          width: "clamp(4px, 0.5vw, 6px)",
          background: BLUE,
        }}
      />

      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          padding: "5% 6% 4% 5%",
          marginLeft: "clamp(4px, 0.5vw, 6px)",
          overflow: "hidden",
        }}
      >
        {/* Header */}
        <div style={{ display: "flex", alignItems: "center", gap: "clamp(8px, 1vw, 14px)", marginBottom: "clamp(12px, 2.5vw, 28px)" }}>
          <ClipboardIcon size="clamp(20px, 3vw, 36px)" />
          <div>
            <h2 style={{ fontSize: "clamp(16px, 2.5vw, 32px)", fontWeight: 700, color: BLUE, margin: 0, letterSpacing: -0.3 }}>
              Metadados
            </h2>
            <p style={{ fontSize: "clamp(8px, 1vw, 13px)", color: "#8a8680", margin: 0, marginTop: "clamp(1px, 0.2vw, 3px)" }}>
              {ap?.nome ?? "Apresentação"}
            </p>
          </div>
        </div>

        {/* Grid de informações */}
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "clamp(10px, 1.8vw, 20px)", flex: 1 }}>
          {/* Coluna 1: Dados gerais */}
          <div style={{ display: "flex", flexDirection: "column", gap: "clamp(6px, 1vw, 12px)" }}>
            <MetaSection title="Fonte dos dados">
              <MetaItem label="Base" value="SRInfo — EMBRAPII" />
              <MetaItem label="Valores monetários" value="Corrigidos pelo IPCA" />
            </MetaSection>

            <MetaSection title="Atualização">
              <MetaItem label="Dados atualizados em" value={refreshDate} />
              {refreshTime && <MetaItem label="Horário" value={refreshTime} />}
              <MetaItem label="Apresentação gerada em" value={geradoEm} />
            </MetaSection>

            <MetaSection title="Apresentação">
              <MetaItem label="Tipo" value={ap?.nome ?? "—"} />
              <MetaItem label="Formato" value={(ap?.formato ?? "pptx").toUpperCase()} />
              <MetaItem label="Slides de dados" value={`${totalSlides}`} />
            </MetaSection>
          </div>

          {/* Coluna 2: Filtros */}
          <div style={{ display: "flex", flexDirection: "column", gap: "clamp(6px, 1vw, 12px)" }}>
            <MetaSection title="Filtros aplicados">
              {activeFiltros.length === 0 ? (
                <p style={{
                  fontSize: "clamp(9px, 1.1vw, 13px)",
                  color: "#8a8680",
                  fontStyle: "italic",
                  margin: 0,
                }}>
                  Nenhum filtro ativo — dados completos
                </p>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: "clamp(3px, 0.5vw, 6px)" }}>
                  {activeFiltros.map(([key, val]) => (
                    <div
                      key={key}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "clamp(4px, 0.6vw, 8px)",
                      }}
                    >
                      <div style={{
                        width: "clamp(4px, 0.5vw, 6px)",
                        height: "clamp(4px, 0.5vw, 6px)",
                        borderRadius: "50%",
                        background: BLUE,
                        flexShrink: 0,
                      }} />
                      <span style={{
                        fontSize: "clamp(8px, 1vw, 12px)",
                        color: "#1a1916",
                      }}>
                        <strong>{FILTER_LABELS[key] ?? key}:</strong>{" "}
                        <span style={{ color: "#555" }}>{val}</span>
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </MetaSection>

            {activeFiltros.length > 0 && (
              <div
                style={{
                  padding: "clamp(6px, 1vw, 12px)",
                  borderRadius: "clamp(4px, 0.5vw, 6px)",
                  background: "#eef2ff",
                  border: "1px solid rgba(27,79,216,0.12)",
                }}
              >
                <p style={{
                  fontSize: "clamp(8px, 0.9vw, 11px)",
                  color: BLUE,
                  margin: 0,
                  lineHeight: 1.5,
                }}>
                  Os dados desta apresentação refletem apenas os registros
                  que atendem aos {activeFiltros.length} filtro(s) listado(s) acima.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginTop: "auto",
          paddingTop: "clamp(8px, 1.5vw, 16px)",
          borderTop: "1px solid #e8e5e0",
        }}>
          <span style={{ fontSize: "clamp(7px, 0.9vw, 11px)", color: "#8a8680" }}>
            AutoDeck — EMBRAPII
          </span>
          <span style={{ fontSize: "clamp(7px, 0.9vw, 11px)", color: "#8a8680" }}>
            {geradoEm}
          </span>
        </div>
      </div>
    </div>
  );
}

function MetaSection({ title, children }) {
  return (
    <div>
      <p style={{
        fontSize: "clamp(8px, 0.9vw, 11px)",
        fontWeight: 700,
        textTransform: "uppercase",
        letterSpacing: "clamp(0.5px, 0.1vw, 1.2px)",
        color: BLUE,
        margin: 0,
        marginBottom: "clamp(4px, 0.6vw, 8px)",
      }}>
        {title}
      </p>
      <div style={{
        display: "flex",
        flexDirection: "column",
        gap: "clamp(2px, 0.4vw, 5px)",
        paddingLeft: "clamp(2px, 0.3vw, 4px)",
      }}>
        {children}
      </div>
    </div>
  );
}

function MetaItem({ label, value }) {
  return (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 8 }}>
      <span style={{ fontSize: "clamp(8px, 1vw, 12px)", color: "#8a8680", flexShrink: 0 }}>
        {label}
      </span>
      <span style={{
        fontSize: "clamp(8px, 1vw, 12px)",
        fontWeight: 600,
        color: "#1a1916",
        textAlign: "right",
        overflow: "hidden",
        textOverflow: "ellipsis",
        whiteSpace: "nowrap",
      }}>
        {value}
      </span>
    </div>
  );
}

function MetadataThumb() {
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "#f8f7f4",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          bottom: 0,
          width: 2,
          background: BLUE,
        }}
      />
      <ClipboardIcon size={14} color={BLUE} />
      <span
        style={{
          fontSize: 7,
          fontWeight: 700,
          color: BLUE,
          marginTop: 2,
          fontFamily: "var(--font-body)",
        }}
      >
        Metadados
      </span>
    </div>
  );
}

export default function SpecialSlide({ slideId, thumbnail = false }) {
  if (slideId === "__capa__") return thumbnail ? <CoverThumb /> : <CoverSlide />;
  if (slideId === "__metadados__") return thumbnail ? <MetadataThumb /> : <MetadataSlide />;
  return null;
}
