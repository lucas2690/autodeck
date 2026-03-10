const fmt = (n) => (n != null ? Math.round(n).toLocaleString("pt-BR") : "—");
const fmtBi = (n) =>
  n != null ? `R$ ${(n / 1e9).toFixed(2).replace(".", ",")}` : "—";
const pct = (parte, total) =>
  total ? `${Math.round((parte / total) * 100)}%` : "—";

export default function SlideProjetosPDI({ data }) {
  if (!data) return <p style={{ color: "#999", fontSize: 12 }}>Carregando…</p>;

  const s = data;
  const emExec = s.projetos_andamento ?? 0;
  const pctExec = s.total_projetos
    ? Math.round((emExec / s.total_projetos) * 100)
    : 0;

  const invTotal = s.investimento_total ?? 0;
  const invExecApprox = s.total_projetos
    ? (invTotal * emExec) / s.total_projetos
    : 0;
  const pctInvExec = invTotal
    ? ((invExecApprox / invTotal) * 100).toFixed(1)
    : "0";

  const pctEmb = pct(s.investimento_embrapii, invTotal);
  const pctEmp = pct(s.investimento_empresas, invTotal);
  const pctUe = pct(s.investimento_ue, invTotal);
  const alav = s.investimento_embrapii
    ? (invTotal / s.investimento_embrapii).toFixed(2).replace(".", ",")
    : "—";

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "#fff",
        padding: "28px 36px",
        fontFamily: "'DM Sans', system-ui, sans-serif",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
        boxSizing: "border-box",
      }}
    >
      {/* Título */}
      <div style={{ marginBottom: 18 }}>
        <h2
          style={{
            margin: 0,
            fontSize: 16,
            fontWeight: 800,
            color: "#1a1a1a",
            letterSpacing: -0.3,
          }}
        >
          PROJETOS DE PD&I CONTRATADOS
        </h2>
        <span style={{ fontSize: 13, fontWeight: 700, color: "#4CAF50" }}>
          2014 A 2026
        </span>
      </div>

      <div style={{ display: "flex", gap: 20, flex: 1, minHeight: 0 }}>
        {/* Coluna esquerda */}
        <div
          style={{
            flex: 1,
            display: "flex",
            flexDirection: "column",
            gap: 12,
          }}
        >
          {/* Card Projetos */}
          <div
            style={{
              border: "2px solid #2196F3",
              borderRadius: 10,
              padding: "12px 16px",
              display: "flex",
              alignItems: "center",
              gap: 16,
              flex: 1,
            }}
          >
            <div style={{ flex: 1 }}>
              <div
                style={{ fontSize: 28, fontWeight: 800, color: "#1a1a1a" }}
              >
                {fmt(s.total_projetos)}
              </div>
              <div
                style={{
                  fontSize: 9,
                  fontWeight: 700,
                  color: "#555",
                  textTransform: "uppercase",
                  letterSpacing: 1,
                }}
              >
                PROJETOS CONTRATADOS
              </div>
              <div style={{ fontSize: 9, color: "#888", marginTop: 2 }}>
                {fmt(emExec)} em execução ({pctExec}% do total)
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div>
                <span
                  style={{ fontSize: 18, fontWeight: 800, color: "#1a1a1a" }}
                >
                  {fmt(s.projetos_concluidos)}
                </span>
                <div
                  style={{
                    fontSize: 8,
                    fontWeight: 600,
                    color: "#555",
                    textTransform: "uppercase",
                  }}
                >
                  PROJETOS CONCLUÍDOS
                </div>
              </div>
              <div style={{ marginTop: 8 }}>
                <span
                  style={{ fontSize: 18, fontWeight: 800, color: "#1a1a1a" }}
                >
                  —
                </span>
                <div
                  style={{
                    fontSize: 8,
                    fontWeight: 600,
                    color: "#555",
                    textTransform: "uppercase",
                  }}
                >
                  PEDIDOS DE PI
                </div>
              </div>
            </div>
          </div>

          {/* Card Empresas */}
          <div
            style={{
              border: "2px solid #2196F3",
              borderRadius: 10,
              padding: "12px 16px",
              display: "flex",
              alignItems: "center",
              gap: 16,
              flex: 1,
            }}
          >
            <div style={{ flex: 1 }}>
              <div
                style={{ fontSize: 28, fontWeight: 800, color: "#1a1a1a" }}
              >
                {fmt(s.total_empresas)}
              </div>
              <div
                style={{
                  fontSize: 9,
                  fontWeight: 700,
                  color: "#555",
                  textTransform: "uppercase",
                  letterSpacing: 1,
                }}
              >
                EMPRESAS APOIADAS
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div>
                <span
                  style={{ fontSize: 18, fontWeight: 800, color: "#1a1a1a" }}
                >
                  —
                </span>
                <div
                  style={{
                    fontSize: 8,
                    fontWeight: 600,
                    color: "#555",
                    textTransform: "uppercase",
                  }}
                >
                  MICRO E PEQUENAS
                </div>
              </div>
              <div style={{ marginTop: 8 }}>
                <span
                  style={{ fontSize: 18, fontWeight: 800, color: "#1a1a1a" }}
                >
                  —
                </span>
                <div
                  style={{
                    fontSize: 8,
                    fontWeight: 600,
                    color: "#555",
                    textTransform: "uppercase",
                  }}
                >
                  1° CONTRATO
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Coluna direita - Investimentos */}
        <div
          style={{
            flex: 1.1,
            display: "flex",
            flexDirection: "column",
            gap: 10,
          }}
        >
          {/* Valor total */}
          <div>
            <div style={{ display: "flex", alignItems: "baseline", gap: 6 }}>
              <span style={{ fontSize: 24, fontWeight: 800, color: "#1565C0" }}>
                {fmtBi(invTotal)}
              </span>
              <span style={{ fontSize: 12, fontWeight: 700, color: "#1565C0" }}>
                bilhões
              </span>
            </div>
            <div style={{ fontSize: 9, color: "#888" }}>
              R$ {(invExecApprox / 1e9).toFixed(2).replace(".", ",")} bi em
              execução ({pctInvExec}% do total)
            </div>
            <div
              style={{
                fontSize: 8,
                fontWeight: 600,
                color: "#555",
                textTransform: "uppercase",
                marginTop: 2,
              }}
            >
              EM PROJETOS DE PD&I DE EMPRESAS
            </div>
          </div>

          {/* Barras de proporção */}
          <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
            <Bar label="EMBRAPII" value={pctEmb} color="#1565C0" />
            <Bar label="EMPRESAS" value={pctEmp} color="#4CAF50" />
            <Bar label="UNIDADES EMBRAPII" value={pctUe} color="#FFC107" />
          </div>

          {/* Alavancagem */}
          <div
            style={{
              background: "#f5f5f5",
              borderRadius: 8,
              padding: "8px 12px",
              marginTop: "auto",
            }}
          >
            <div style={{ fontSize: 8, color: "#888" }}>
              A cada R$ 1,00 aportado pela Embrapii foram{" "}
              <strong>alavancados</strong>
            </div>
            <div style={{ display: "flex", alignItems: "baseline", gap: 4 }}>
              <span style={{ fontSize: 8, color: "#4CAF50" }}>↑</span>
              <span style={{ fontSize: 16, fontWeight: 800, color: "#1a1a1a" }}>
                R$ {alav}
              </span>
              <span style={{ fontSize: 9, color: "#555" }}>para PD&I</span>
            </div>
          </div>
        </div>
      </div>

      {/* Rodapé */}
      <div
        style={{
          fontSize: 7,
          color: "#aaa",
          marginTop: 8,
          borderTop: "1px solid #eee",
          paddingTop: 4,
        }}
      >
        Data de atualização dos dados:{" "}
        {new Date().toLocaleDateString("pt-BR")} | Fonte: SRInfo; Valores
        atualizados pelo IPCA
      </div>
    </div>
  );
}

function Bar({ label, value, color }) {
  const num = parseInt(value) || 0;
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <div
        style={{
          height: 22,
          width: `${Math.max(num * 1.5, 20)}%`,
          background: color,
          borderRadius: 4,
          display: "flex",
          alignItems: "center",
          paddingLeft: 8,
        }}
      >
        <span style={{ fontSize: 11, fontWeight: 800, color: "#fff" }}>
          {value}
        </span>
      </div>
      <span
        style={{
          fontSize: 9,
          fontWeight: 700,
          color: "#333",
          whiteSpace: "nowrap",
        }}
      >
        {label}
      </span>
    </div>
  );
}
