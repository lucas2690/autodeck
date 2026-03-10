import { useEffect, useState, useMemo } from "react";
import { useStore } from "../store";
import { SLIDES, getSlideById, isSpecialSlide } from "../config/slides";
import { APRESENTACOES } from "../config/apresentacoes";
import { PRIMARY_SECTIONS, SECONDARY_SECTIONS } from "../config/filtros";

const ALL_SECONDARY_KEYS = SECONDARY_SECTIONS.flatMap((s) => s.filters.map((f) => f.key));

function FilterSelect({ label, value, options, onChange, active }) {
  const cx = active ? "f-select f-select--active" : "f-select";
  return (
    <div>
      <label style={{
        fontSize: 9, fontWeight: 500, display: "block", marginBottom: 2,
        color: active ? "var(--accent)" : "var(--text-muted)",
      }}>
        {label}
      </label>
      <select value={value} onChange={(e) => onChange(e.target.value)} className={cx}>
        {options.map((o) => <option key={o}>{o}</option>)}
      </select>
    </div>
  );
}

function SectionTitle({ children }) {
  return (
    <p style={{
      fontSize: 9, fontWeight: 700, textTransform: "uppercase", letterSpacing: 1.2,
      color: "var(--text-muted)", margin: 0, padding: "0 0 5px",
    }}>
      {children}
    </p>
  );
}

export default function LeftPanel() {
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const toggleSlide = useStore((s) => s.toggleSlide);
  const slideAtual = useStore((s) => s.slideAtual);
  const setSlideAtual = useStore((s) => s.setSlideAtual);
  const collapsed = useStore((s) => s.leftCollapsed);
  const toggle = useStore((s) => s.toggleLeftPanel);
  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const ueList = useStore((s) => s.ueList);
  const selectedUeCodigo = useStore((s) => s.selectedUeCodigo);
  const setSelectedUeCodigo = useStore((s) => s.setSelectedUeCodigo);
  const loadUeList = useStore((s) => s.loadUeList);

  const isRelatorioUe = apresentacaoId === "relatorio_ue";

  const { slidesPool, gruposPool } = useMemo(() => {
    const ap = APRESENTACOES.find((a) => a.id === apresentacaoId);
    const ids = ap ? ap.slides_default : [];
    const pool = ids.map(getSlideById).filter(Boolean);
    const grupos = [...new Set(pool.map((s) => s.grupo))];
    return { slidesPool: pool, gruposPool: grupos };
  }, [apresentacaoId]);

  const filtersOpen = useStore((s) => s.filtersOpen);
  const toggleFilters = useStore((s) => s.toggleFilters);
  const filtros = useStore((s) => s.filtros);
  const setFiltro = useStore((s) => s.setFiltro);
  const resetFiltros = useStore((s) => s.resetFiltros);
  const filterOptions = useStore((s) => s.filterOptions);
  const loadFilterOptions = useStore((s) => s.loadFilterOptions);

  const [showAdvanced, setShowAdvanced] = useState(false);

  const activeCount = Object.values(filtros).filter((v) => v !== "Todos").length;
  const advancedActiveCount = ALL_SECONDARY_KEYS.filter((k) => filtros[k] !== "Todos").length;

  useEffect(() => {
    if (filtersOpen && Object.keys(filterOptions).length === 0) loadFilterOptions();
  }, [filtersOpen]);

  useEffect(() => {
    if (!isRelatorioUe) return;
    if (ueList.length === 0) {
      loadUeList();
    } else if (!selectedUeCodigo) {
      setSelectedUeCodigo(ueList[0].codigo);
    }
  }, [isRelatorioUe, ueList.length]);

  useEffect(() => {
    const onKey = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.code === "KeyF") {
        e.preventDefault();
        if (collapsed) toggle();
        toggleFilters();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [collapsed, toggle, toggleFilters]);

  const handleTabClick = (tab) => {
    if (collapsed) toggle();
    if (tab === "filters") { if (!filtersOpen) toggleFilters(); }
    else { if (filtersOpen) toggleFilters(); }
  };

  const PANEL_WIDTH = 272;

  const renderPrimarySection = (section) => (
    <div key={section.label} style={{ marginBottom: 16 }}>
      <SectionTitle>{section.label}</SectionTitle>
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {section.filters.map((f) => {
          if (f.type === "year_range") {
            const fromVal = filtros[f.keys.from];
            const toVal = filtros[f.keys.to];
            return (
              <div key={f.key} style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                <FilterSelect
                  label="De"
                  value={fromVal}
                  options={filterOptions[f.keys.from] || ["Todos"]}
                  onChange={(v) => setFiltro(f.keys.from, v)}
                  active={fromVal !== "Todos"}
                />
                <FilterSelect
                  label="Até"
                  value={toVal}
                  options={filterOptions[f.keys.to] || ["Todos"]}
                  onChange={(v) => setFiltro(f.keys.to, v)}
                  active={toVal !== "Todos"}
                />
              </div>
            );
          }
          const isActive = filtros[f.key] !== "Todos";
          return (
            <FilterSelect
              key={f.key}
              label={f.label}
              value={filtros[f.key]}
              options={filterOptions[f.key] || ["Todos"]}
              onChange={(v) => setFiltro(f.key, v)}
              active={isActive}
            />
          );
        })}
      </div>
    </div>
  );

  const renderSecondarySection = (section) => (
    <div key={section.label} style={{ marginBottom: 14 }}>
      <SectionTitle>{section.label}</SectionTitle>
      <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
        {section.filters.map((f) => {
          const isActive = filtros[f.key] !== "Todos";
          return (
            <div key={f.key}>
              <label style={{
                fontSize: 9, fontWeight: 500, display: "block", marginBottom: 2,
                color: isActive ? "var(--accent)" : "var(--text-muted)",
              }}>
                {f.label}
              </label>
              <select
                value={filtros[f.key]}
                onChange={(e) => setFiltro(f.key, e.target.value)}
                className={isActive ? "f-select f-select--active" : "f-select"}
              >
                {(filterOptions[f.key] || ["Todos"]).map((o) => (
                  <option key={o}>{o}</option>
                ))}
              </select>
            </div>
          );
        })}
      </div>
    </div>
  );

  return (
    <aside
      style={{
        width: collapsed ? 42 : PANEL_WIDTH,
        borderRight: "1px solid var(--border)",
        display: "flex",
        flexDirection: "column",
        background: "var(--surface)",
        flexShrink: 0,
        transition: "width 0.2s cubic-bezier(0.4,0,0.2,1)",
        overflow: "hidden",
      }}
    >
      {/* Header */}
      {!collapsed && (
        <div style={{
          height: 41, display: "flex", alignItems: "stretch",
          borderBottom: "1px solid var(--border)", flexShrink: 0,
        }}>
          <button
            onClick={() => handleTabClick("overview")}
            style={{
              flex: 1, border: "none", background: "none", cursor: "pointer",
              fontSize: 11, fontWeight: 600, textTransform: "uppercase", letterSpacing: 0.8,
              fontFamily: "var(--font-body)", padding: "0 8px", whiteSpace: "nowrap",
              color: !filtersOpen ? "var(--accent)" : "var(--text-muted)",
              borderBottom: `2px solid ${!filtersOpen ? "var(--accent)" : "transparent"}`,
              transition: "color 0.15s, border-color 0.15s",
            }}
          >
            Visão Geral
          </button>
          <button
            onClick={() => handleTabClick("filters")}
            style={{
              flex: 1, border: "none", background: "none", cursor: "pointer",
              fontSize: 11, fontWeight: 600, textTransform: "uppercase", letterSpacing: 0.8,
              fontFamily: "var(--font-body)", padding: "0 8px", whiteSpace: "nowrap",
              color: filtersOpen ? "var(--accent)" : "var(--text-muted)",
              borderBottom: `2px solid ${filtersOpen ? "var(--accent)" : "transparent"}`,
              transition: "color 0.15s, border-color 0.15s",
              display: "flex", alignItems: "center", justifyContent: "center", gap: 5,
            }}
          >
            Filtros
            {activeCount > 0 && (
              <span style={{
                background: "var(--accent)", color: "white", fontSize: 8, fontWeight: 700,
                minWidth: 15, height: 15, borderRadius: 8,
                display: "inline-flex", alignItems: "center", justifyContent: "center", lineHeight: 1,
              }}>
                {activeCount}
              </span>
            )}
          </button>
          <button
            className="panel-toggle-btn"
            onClick={toggle}
            title="Minimizar painel"
            style={{
              background: "none", border: "none", cursor: "pointer",
              color: "var(--text-muted)", fontSize: 16, lineHeight: 1,
              padding: "0 8px", display: "flex", alignItems: "center",
              justifyContent: "center", borderRadius: 0, flexShrink: 0,
            }}
          >
            «
          </button>
        </div>
      )}

      {/* Barra minimizada */}
      {collapsed && (
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4, padding: "8px 0" }}>
          <button
            className="panel-toggle-btn" onClick={toggle} title="Expandir painel"
            style={{
              background: "none", border: "none", cursor: "pointer", color: "var(--text-muted)",
              fontSize: 16, lineHeight: 1, width: 28, height: 24,
              display: "flex", alignItems: "center", justifyContent: "center",
              borderRadius: "var(--radius-sm)", marginBottom: 4,
            }}
          >»</button>
          <div style={{ width: 20, height: 1, background: "var(--border)", marginBottom: 4 }} />
          <button
            onClick={() => { toggle(); if (filtersOpen) toggleFilters(); }}
            title={`${slidesAtivos.length} slide(s)`}
            style={{
              width: 30, height: 30, borderRadius: "var(--radius-sm)", background: "transparent",
              border: "1px solid var(--border)", display: "flex", alignItems: "center",
              justifyContent: "center", cursor: "pointer", position: "relative",
            }}
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <rect x="2" y="3" width="20" height="14" rx="2" /><line x1="8" y1="21" x2="16" y2="21" /><line x1="12" y1="17" x2="12" y2="21" />
            </svg>
            <span style={{
              position: "absolute", top: -5, right: -5, background: "var(--accent)", color: "white",
              fontSize: 7, fontWeight: 700, minWidth: 13, height: 13, borderRadius: 7,
              display: "flex", alignItems: "center", justifyContent: "center", lineHeight: 1,
            }}>{slidesAtivos.length}</span>
          </button>
          <button
            onClick={() => { toggle(); if (!filtersOpen) toggleFilters(); }}
            title={activeCount > 0 ? `${activeCount} filtro(s)` : "Filtros"}
            style={{
              width: 30, height: 30, borderRadius: "var(--radius-sm)", background: "transparent",
              border: "1px solid var(--border)", display: "flex", alignItems: "center",
              justifyContent: "center", cursor: "pointer", position: "relative",
            }}
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3" />
            </svg>
            {activeCount > 0 && (
              <span style={{
                position: "absolute", top: -5, right: -5, background: "var(--accent)", color: "white",
                fontSize: 7, fontWeight: 700, minWidth: 13, height: 13, borderRadius: 7,
                display: "flex", alignItems: "center", justifyContent: "center", lineHeight: 1,
              }}>{activeCount}</span>
            )}
          </button>
        </div>
      )}

      {/* Seletor de UE (relatório por UE) */}
      {!collapsed && !filtersOpen && isRelatorioUe && (
        <div style={{ flex: 1, overflowY: "auto", padding: 14 }}>
          <SectionTitle>Unidade EMBRAPII</SectionTitle>
          <p style={{
            fontSize: 10, color: "var(--text-muted)", marginBottom: 10, lineHeight: 1.5,
          }}>
            Selecione a unidade para gerar a ficha com todos os dados disponíveis.
          </p>
          <select
            value={selectedUeCodigo || ""}
            onChange={(e) => setSelectedUeCodigo(e.target.value || null)}
            className={selectedUeCodigo ? "f-select f-select--active" : "f-select"}
            style={{ width: "100%", marginBottom: 14 }}
          >
            <option value="">— Selecione uma unidade —</option>
            {ueList.map((ue) => (
              <option key={ue.codigo} value={ue.codigo}>{ue.nome}</option>
            ))}
          </select>

          {selectedUeCodigo && (() => {
            const ue = ueList.find((u) => u.codigo === selectedUeCodigo);
            return ue ? (
              <div style={{
                padding: "10px 12px", borderRadius: "var(--radius-sm)",
                border: "1px solid var(--accent)", background: "var(--accent-soft)",
                marginBottom: 18,
              }}>
                <p style={{ fontSize: 12, fontWeight: 600, color: "var(--accent)", marginBottom: 4 }}>
                  {ue.nome}
                </p>
                <p style={{ fontSize: 10, color: "var(--text-muted)", margin: 0 }}>
                  Pronto para exportar a ficha em PDF.
                </p>
              </div>
            ) : null;
          })()}

          <div style={{ marginTop: 8 }}>
            <SectionTitle>Sobre o Relatório</SectionTitle>
            <p style={{ fontSize: 10, color: "var(--text-muted)", lineHeight: 1.6 }}>
              Gera uma ficha em PDF no formato retrato (A4) com todos os dados
              da unidade: portfólio de projetos, investimentos (nominal e IPCA)
              e ecossistema (empresas e pesquisadores).
            </p>
          </div>
        </div>
      )}

      {/* Visão Geral (slides) */}
      {!collapsed && !filtersOpen && !isRelatorioUe && (
        <div style={{ flex: 1, overflowY: "auto", padding: 14 }}>
          {slidesPool.length === 0 && (
            <p style={{ fontSize: 12, color: "var(--text-muted)", textAlign: "center", marginTop: 32, lineHeight: 1.6 }}>
              Nenhum slide nesta apresentação.<br />
              Selecione outro tipo na barra superior.
            </p>
          )}
          {gruposPool.map((grupo) => (
            <div key={grupo} style={{ marginBottom: 18 }}>
              <p style={{
                fontSize: 10, fontWeight: 700, textTransform: "uppercase",
                letterSpacing: 1.5, color: "var(--text-muted)", marginBottom: 6,
              }}>{grupo}</p>
              {slidesPool.filter((s) => s.grupo === grupo).map((slide) => {
                const special = isSpecialSlide(slide.id);
                const ativo = special || slidesAtivos.includes(slide.id);
                const atual = slideAtual === slide.id;
                return (
                  <div
                    key={slide.id}
                    onClick={() => setSlideAtual(slide.id)}
                    style={{
                      display: "flex", alignItems: "center", gap: 8,
                      padding: "7px 10px", borderRadius: "var(--radius-sm)",
                      cursor: "pointer", marginBottom: 2,
                      background: atual ? "var(--accent-soft)" : "transparent",
                      border: `1px solid ${atual ? "var(--accent)" : "transparent"}`,
                    }}
                  >
                    {special ? (
                      <div style={{
                        width: 13, height: 13, borderRadius: 3,
                        background: "var(--accent)", display: "flex",
                        alignItems: "center", justifyContent: "center", flexShrink: 0,
                      }}>
                        <svg width="8" height="8" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                          {slide.id === "__capa__"
                            ? <rect x="3" y="3" width="18" height="18" rx="2" />
                            : <><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /><rect x="8" y="2" width="8" height="4" rx="1" /></>}
                        </svg>
                      </div>
                    ) : (
                      <input
                        type="checkbox" checked={ativo}
                        onChange={(e) => { e.stopPropagation(); toggleSlide(slide.id); }}
                        style={{ accentColor: "var(--accent)", cursor: "pointer", margin: 0 }}
                      />
                    )}
                    <span style={{
                      fontSize: 12, fontWeight: atual ? 600 : 400,
                      color: atual ? "var(--accent)" : special ? "var(--text-muted)" : "var(--text)",
                      flex: 1, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis",
                      fontStyle: special ? "italic" : "normal",
                    }}>{slide.nome}</span>
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      )}

      {/* Filtros */}
      {!collapsed && filtersOpen && (
        <div style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" }}>
          <div style={{ flex: 1, overflowY: "auto", padding: "14px 14px 10px" }}>

            {PRIMARY_SECTIONS.map(renderPrimarySection)}

            {/* Accordion: avançados */}
            <div style={{ borderTop: "1px solid var(--border)", marginTop: 2 }}>
              <button
                onClick={() => setShowAdvanced((v) => !v)}
                style={{
                  width: "100%", display: "flex", alignItems: "center", gap: 6,
                  padding: "10px 0 8px", background: "none", border: "none",
                  cursor: "pointer", fontFamily: "var(--font-body)",
                }}
              >
                <svg
                  width="10" height="10" viewBox="0 0 24 24" fill="none"
                  stroke="var(--text-muted)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"
                  style={{ transition: "transform 0.2s", transform: showAdvanced ? "rotate(90deg)" : "rotate(0deg)", flexShrink: 0 }}
                >
                  <polyline points="9 18 15 12 9 6" />
                </svg>
                <span style={{ fontSize: 10, fontWeight: 600, color: "var(--text-muted)", letterSpacing: 0.2 }}>
                  Avançados
                </span>
                {advancedActiveCount > 0 && (
                  <span style={{
                    background: "var(--accent)", color: "white", fontSize: 8, fontWeight: 700,
                    minWidth: 15, height: 15, borderRadius: 8,
                    display: "inline-flex", alignItems: "center", justifyContent: "center", lineHeight: 1,
                    marginLeft: "auto",
                  }}>
                    {advancedActiveCount}
                  </span>
                )}
              </button>

              {showAdvanced && (
                <div style={{ paddingTop: 2 }}>
                  {SECONDARY_SECTIONS.map(renderSecondarySection)}
                </div>
              )}
            </div>
          </div>

          {activeCount > 0 && (
            <div style={{ padding: "10px 14px", borderTop: "1px solid var(--border)", flexShrink: 0 }}>
              <button
                onClick={resetFiltros}
                style={{
                  width: "100%", padding: "7px 0", borderRadius: "var(--radius-sm)",
                  border: "1px solid var(--border)", background: "var(--surface)",
                  color: "var(--text-muted)", fontSize: 11, fontWeight: 600,
                  cursor: "pointer", fontFamily: "var(--font-body)",
                }}
              >
                Limpar Filtros
              </button>
            </div>
          )}
        </div>
      )}
    </aside>
  );
}
