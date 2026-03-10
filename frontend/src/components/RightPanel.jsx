import { useState } from "react";
import { useStore } from "../store";

const fmtCurrency = (n) => {
  if (n == null || isNaN(n)) return "—";
  if (n >= 1e9) return `R$ ${(n / 1e9).toFixed(2)} bi`;
  if (n >= 1e6) return `R$ ${(n / 1e6).toFixed(1)} mi`;
  if (n >= 1e3) return `R$ ${(n / 1e3).toFixed(0)}K`;
  return `R$ ${n.toLocaleString("pt-BR")}`;
};

const fmtNum = (n) => (n != null ? n.toLocaleString("pt-BR") : "—");

function Section({ label, children }) {
  return (
    <div style={{ marginBottom: 2 }}>
      <p
        style={{
          fontSize: 10,
          fontWeight: 600,
          textTransform: "uppercase",
          letterSpacing: 1,
          color: "var(--text-muted)",
          marginBottom: 5,
          paddingLeft: 2,
        }}
      >
        {label}
      </p>
      {children}
    </div>
  );
}

function GroupCard({ children }) {
  return (
    <div
      style={{
        borderRadius: "var(--radius-sm)",
        border: "1px solid var(--border)",
        overflow: "hidden",
      }}
    >
      {children}
    </div>
  );
}

function Row({ label, value, dot, bold, sub }) {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: sub ? "4px 10px 4px 22px" : "6px 10px",
        gap: 6,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 6, minWidth: 0 }}>
        {dot && (
          <div
            style={{
              width: 5,
              height: 5,
              borderRadius: "50%",
              background: dot,
              flexShrink: 0,
            }}
          />
        )}
        <span
          style={{
            fontSize: sub ? 9 : 10,
            color: "var(--text-muted)",
            opacity: sub ? 0.7 : 1,
            whiteSpace: "nowrap",
          }}
        >
          {label}
        </span>
      </div>
      <span
        style={{
          fontSize: bold ? 13 : 11,
          fontWeight: bold ? 700 : 600,
          color: "var(--text)",
          fontFamily: "var(--font-mono)",
          letterSpacing: -0.3,
          whiteSpace: "nowrap",
        }}
      >
        {value}
      </span>
    </div>
  );
}

function Divider() {
  return <div style={{ height: 1, background: "var(--border)", margin: "0 10px" }} />;
}

function HighlightCard({ label, value }) {
  return (
    <div
      style={{
        padding: "8px 10px",
        borderRadius: "var(--radius-sm)",
        background: "var(--bg)",
        display: "flex",
        alignItems: "baseline",
        justifyContent: "space-between",
        gap: 8,
      }}
    >
      <span style={{ fontSize: 10, color: "var(--text-muted)", whiteSpace: "nowrap" }}>
        {label}
      </span>
      <span
        style={{
          fontSize: 14,
          fontWeight: 700,
          color: "var(--accent)",
          fontFamily: "var(--font-mono)",
          letterSpacing: -0.3,
          whiteSpace: "nowrap",
        }}
      >
        {value}
      </span>
    </div>
  );
}

export default function RightPanel() {
  const summary = useStore((s) => s.summary);
  const filtros = useStore((s) => s.filtros);
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const generatePptx = useStore((s) => s.generatePptx);
  const generatePdf = useStore((s) => s.generatePdf);
  const generateRelatorioUe = useStore((s) => s.generateRelatorioUe);
  const apresentacaoFormato = useStore((s) => s.apresentacaoFormato);
  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const selectedUeCodigo = useStore((s) => s.selectedUeCodigo);
  const collapsed = useStore((s) => s.rightCollapsed);
  const toggle = useStore((s) => s.toggleRightPanel);

  const isRelatorioUe = apresentacaoId === "relatorio_ue";

  const [valMode, setValMode] = useState("ipca");
  const s = summary;
  const isIpca = valMode === "ipca";

  const scope =
    (filtros.uf !== "Todos" ? filtros.uf : "Brasil") +
    " · " +
    (filtros.periodo !== "Todos" ? filtros.periodo : "Todos os anos");

  const vTotal = s ? (isIpca ? s.ipca_total : s.nominal_total) : 0;
  const vEmbrapii = s ? (isIpca ? s.ipca_embrapii : s.nominal_embrapii) : 0;
  const vEmpresa = s ? (isIpca ? s.ipca_empresa : s.nominal_empresa) : 0;
  const vUe = s ? (isIpca ? s.ipca_ue : s.nominal_ue) : 0;
  const vSebrae = s ? (isIpca ? s.ipca_sebrae : s.nominal_sebrae) : 0;
  const vTicket = s ? (isIpca ? s.ipca_ticket : s.nominal_ticket) : 0;

  return (
    <aside
      style={{
        width: collapsed ? 42 : 244,
        borderLeft: "1px solid var(--border)",
        background: "var(--surface)",
        display: "flex",
        flexDirection: "column",
        flexShrink: 0,
        transition: "width 0.2s cubic-bezier(0.4,0,0.2,1)",
        overflow: "hidden",
      }}
    >
      {/* Header */}
      <div
        style={{
          height: 41,
          display: "flex",
          alignItems: "center",
          padding: "0 10px",
          borderBottom: "1px solid var(--border)",
          flexShrink: 0,
          justifyContent: collapsed ? "center" : "flex-start",
          gap: 8,
        }}
      >
        <button
          className="panel-toggle-btn"
          onClick={toggle}
          title={collapsed ? "Expandir painel" : "Minimizar painel"}
          style={{
            background: "none",
            border: "none",
            cursor: "pointer",
            color: "var(--text-muted)",
            fontSize: 16,
            lineHeight: 1,
            padding: 2,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            borderRadius: "var(--radius-sm)",
            flexShrink: 0,
          }}
        >
          {collapsed ? "«" : "»"}
        </button>
        {!collapsed && (
          <span
            style={{
              fontSize: 11,
              fontWeight: 600,
              textTransform: "uppercase",
              letterSpacing: 1,
              color: "var(--text-muted)",
              whiteSpace: "nowrap",
            }}
          >
            Resumo
          </span>
        )}
      </div>

      {!collapsed && (
        <>
          <div
            style={{
              flex: 1,
              overflowY: "auto",
              padding: "8px 10px 14px",
              display: "flex",
              flexDirection: "column",
              gap: 12,
            }}
          >
            {/* Escopo */}
            <div
              style={{
                fontSize: 10,
                color: "var(--text-muted)",
                opacity: 0.65,
                paddingLeft: 2,
              }}
            >
              {scope}
            </div>

            {!s ? (
              <p
                style={{
                  fontSize: 12,
                  color: "var(--text-muted)",
                  textAlign: "center",
                  marginTop: 24,
                }}
              >
                Carregando dados…
              </p>
            ) : (
              <>
                {/* Portfolio */}
                <Section label="Portfólio">
                  <GroupCard>
                    <Row label="Unidades EMBRAPII" value={fmtNum(s.ues_ativas)} bold />
                    <Divider />
                    <Row label="Projetos" value={fmtNum(s.total_projetos)} bold />
                    <Row label="Em andamento" value={fmtNum(s.projetos_andamento)} dot="var(--warning)" sub />
                    <Row label="Concluídos" value={fmtNum(s.projetos_concluidos)} dot="var(--success)" sub />
                    {s.projetos_encerrados > 0 && (
                      <Row label="Encerrados" value={fmtNum(s.projetos_encerrados)} dot="var(--text-muted)" sub />
                    )}
                    {s.projetos_atrasados > 0 && (
                      <Row label="Atrasados" value={fmtNum(s.projetos_atrasados)} dot="var(--danger)" sub />
                    )}
                  </GroupCard>
                </Section>

                {/* Investimento */}
                <Section label="Investimento">
                  {/* Toggle Nominal / IPCA */}
                  <div
                    style={{
                      display: "flex",
                      marginBottom: 6,
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--border)",
                      overflow: "hidden",
                    }}
                  >
                    {["ipca", "nominal"].map((mode) => (
                      <button
                        key={mode}
                        onClick={() => setValMode(mode)}
                        style={{
                          flex: 1,
                          padding: "4px 0",
                          border: "none",
                          background: valMode === mode ? "var(--bg)" : "transparent",
                          fontSize: 9,
                          fontWeight: 600,
                          textTransform: "uppercase",
                          letterSpacing: 0.6,
                          fontFamily: "var(--font-body)",
                          color: valMode === mode ? "var(--text)" : "var(--text-muted)",
                          cursor: "pointer",
                          transition: "all 0.15s",
                        }}
                      >
                        {mode === "nominal" ? "Nominal" : "Corrigido IPCA"}
                      </button>
                    ))}
                  </div>

                  <HighlightCard label="Total" value={fmtCurrency(vTotal)} />

                  <div style={{ height: 4 }} />

                  <GroupCard>
                    <Row label="EMBRAPII" value={fmtCurrency(vEmbrapii)} dot="var(--accent)" />
                    <Divider />
                    <Row label="Empresas" value={fmtCurrency(vEmpresa)} dot="var(--success)" />
                    <Divider />
                    <Row label="Unidades EMBRAPII" value={fmtCurrency(vUe)} dot="var(--text-muted)" />
                    {vSebrae > 0 && (
                      <>
                        <Divider />
                        <Row label="Sebrae" value={fmtCurrency(vSebrae)} dot="var(--warning)" />
                      </>
                    )}
                  </GroupCard>

                  <div style={{ height: 4 }} />

                  <div
                    style={{
                      padding: "6px 10px",
                      borderRadius: "var(--radius-sm)",
                      background: "var(--bg)",
                      display: "flex",
                      alignItems: "baseline",
                      justifyContent: "space-between",
                    }}
                  >
                    <span style={{ fontSize: 9, color: "var(--text-muted)" }}>
                      Ticket médio / projeto
                    </span>
                    <span
                      style={{
                        fontSize: 11,
                        fontWeight: 600,
                        color: "var(--text)",
                        fontFamily: "var(--font-mono)",
                        letterSpacing: -0.3,
                      }}
                    >
                      {fmtCurrency(vTicket)}
                    </span>
                  </div>
                </Section>

                {/* Ecossistema */}
                <Section label="Ecossistema">
                  <GroupCard>
                    <Row label="Empresas parceiras" value={fmtNum(s.total_empresas)} />
                    <Divider />
                    <Row label="Pesquisadores" value={fmtNum(s.total_equipe)} />
                    {s.total_estudantes > 0 && (
                      <>
                        <Divider />
                        <Row label="Estudantes envolvidos" value={fmtNum(s.total_estudantes)} />
                      </>
                    )}
                  </GroupCard>
                </Section>
              </>
            )}
          </div>

          {/* Footer — alinhado com filmstrip do CenterPanel */}
          <div
            style={{
              padding: "10px 10px",
              borderTop: "1px solid var(--border)",
              background: "var(--surface)",
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              gap: 8,
              flexShrink: 0,
              minHeight: 105,
            }}
          >
            <div
              style={{
                fontSize: 10,
                color: "var(--text-muted)",
                paddingLeft: 2,
              }}
            >
              {isRelatorioUe
                ? (selectedUeCodigo ? "1 unidade selecionada" : "Nenhuma unidade selecionada")
                : <><strong>{slidesAtivos.length}</strong> slide(s) selecionado(s)</>}
            </div>
            <button
              onClick={
                isRelatorioUe
                  ? generateRelatorioUe
                  : (apresentacaoFormato === "pdf" ? generatePdf : generatePptx)
              }
              disabled={isRelatorioUe && !selectedUeCodigo}
              style={{
                width: "100%",
                padding: "9px 0",
                borderRadius: "var(--radius-sm)",
                border: "none",
                background: "var(--accent)",
                color: "white",
                fontWeight: 700,
                fontSize: 12,
                cursor: (isRelatorioUe && !selectedUeCodigo) ? "default" : "pointer",
                fontFamily: "var(--font-body)",
                opacity: (isRelatorioUe && !selectedUeCodigo) ? 0.5 : 1,
              }}
            >
              ↓ Exportar {isRelatorioUe ? "Ficha PDF" : (apresentacaoFormato === "pdf" ? "PDF" : "Apresentação")}
            </button>
          </div>
        </>
      )}
    </aside>
  );
}
