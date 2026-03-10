import { useEffect, useMemo } from "react";
import { useStore } from "../store";
import { SLIDES, getSlideById, isSpecialSlide } from "../config/slides";
import SpecialSlide from "./SpecialSlide";
import logoSmall from "../assets/AutoDeck_48.png";

export default function CenterPanel() {
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const slideAtual = useStore((s) => s.slideAtual);
  const setSlideAtual = useStore((s) => s.setSlideAtual);
  const filtros = useStore((s) => s.filtros);
  const dataReady = useStore((s) => s.dataReady);
  const exportSlideExcel = useStore((s) => s.exportSlideExcel);

  const apresentacaoId = useStore((s) => s.apresentacaoId);
  const selectedUeCodigo = useStore((s) => s.selectedUeCodigo);
  const ueList = useStore((s) => s.ueList);
  const uePreviewImage = useStore((s) => s.uePreviewImage);
  const uePreviewLoading = useStore((s) => s.uePreviewLoading);
  const loadUePreview = useStore((s) => s.loadUePreview);

  const previewImage = useStore((s) => s.previewImage);
  const previewLoading = useStore((s) => s.previewLoading);
  const previewError = useStore((s) => s.previewError);
  const previewCache = useStore((s) => s.previewCache);
  const loadPreview = useStore((s) => s.loadPreview);
  const loadAllPreviews = useStore((s) => s.loadAllPreviews);

  const activeSlides = useMemo(
    () => slidesAtivos.map(getSlideById).filter(Boolean),
    [slidesAtivos]
  );

  const slideInfo = getSlideById(slideAtual);
  const isSpecial = isSpecialSlide(slideAtual);

  const filtrosKey = useMemo(() => JSON.stringify(filtros), [filtros]);

  useEffect(() => {
    if (!dataReady) return;
    loadAllPreviews();
  }, [filtrosKey, dataReady]);

  useEffect(() => {
    if (!dataReady || !slideAtual || isSpecial) return;
    const cached = useStore.getState().previewCache[slideAtual];
    if (cached) {
      useStore.setState({ previewImage: cached, previewLoading: false, previewError: null });
    } else {
      loadPreview(slideAtual);
    }
  }, [slideAtual, isSpecial]);

  useEffect(() => {
    if (apresentacaoId === "relatorio_ue" && selectedUeCodigo && dataReady) {
      loadUePreview();
    }
  }, [apresentacaoId, selectedUeCodigo, filtrosKey, dataReady]);

  if (apresentacaoId === "relatorio_ue") {
    const selectedUe = ueList.find((u) => u.codigo === selectedUeCodigo);
    return (
      <main style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden", background: "var(--bg)" }}>
        {/* Header com nome da UE */}
        {selectedUe && (
          <div style={{
            height: 41, display: "flex", alignItems: "center", gap: 10,
            padding: "0 16px", borderBottom: "1px solid var(--border)",
            background: "var(--surface)", flexShrink: 0,
          }}>
            <span style={{ fontSize: 15, fontWeight: 600, color: "var(--text)" }}>
              {selectedUe.nome}
            </span>
            <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
              Ficha da Unidade EMBRAPII
            </span>
          </div>
        )}

        {/* Área do preview */}
        <div style={{
          flex: 1, display: "flex", alignItems: "center", justifyContent: "center",
          padding: 16, overflow: "auto",
        }}>
          {!selectedUeCodigo ? (
            <div style={{ textAlign: "center", maxWidth: 440, padding: "0 24px" }}>
              <div style={{
                width: 56, height: 56, borderRadius: 16,
                background: "var(--accent-soft)", border: "1px solid var(--accent)",
                display: "flex", alignItems: "center", justifyContent: "center",
                margin: "0 auto 16px",
              }}>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                  <line x1="16" y1="13" x2="8" y2="13" />
                  <line x1="16" y1="17" x2="8" y2="17" />
                  <polyline points="10 9 9 9 8 9" />
                </svg>
              </div>
              <h2 style={{ fontSize: 18, fontWeight: 600, color: "var(--text)", marginBottom: 8 }}>
                Ficha da Unidade EMBRAPII
              </h2>
              <p style={{ fontSize: 13, color: "var(--text-muted)", lineHeight: 1.6 }}>
                Selecione uma unidade no painel à esquerda para visualizar o preview da ficha em PDF.
              </p>
            </div>
          ) : uePreviewLoading ? (
            <div style={{ textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
              <div className="slide-loading-logo-wrap">
                <div className="slide-loading-ring" />
                <img
                  src={logoSmall}
                  alt="Carregando"
                  style={{
                    width: 36, height: 36, borderRadius: 10, objectFit: "contain",
                    position: "relative", zIndex: 1,
                    animation: "slideLoadBreath 2s ease-in-out infinite",
                  }}
                />
              </div>
              <p style={{ fontSize: 12, color: "var(--text-muted)" }}>Gerando preview da ficha…</p>
              <style>{`
                .slide-loading-logo-wrap {
                  position: relative; width: 56px; height: 56px;
                  display: flex; align-items: center; justify-content: center;
                }
                .slide-loading-ring {
                  position: absolute; inset: 0; border-radius: 50%;
                  border: 2px solid var(--border); border-top-color: var(--accent);
                  animation: spin 1s linear infinite;
                }
                @keyframes slideLoadBreath {
                  0%, 100% { transform: scale(1); opacity: 0.85; }
                  50% { transform: scale(1.06); opacity: 1; }
                }
              `}</style>
            </div>
          ) : uePreviewImage ? (
            <div style={{ width: "100%", maxWidth: 520, margin: "0 auto" }}>
              <div style={{
                aspectRatio: "210 / 297",
                background: "var(--surface)",
                borderRadius: "var(--radius-lg)",
                border: "1px solid var(--border)",
                boxShadow: "var(--shadow)",
                overflow: "hidden",
              }}>
                <img
                  src={uePreviewImage}
                  alt="Preview da ficha"
                  style={{ width: "100%", height: "100%", objectFit: "contain" }}
                />
              </div>
            </div>
          ) : (
            <div style={{ textAlign: "center", color: "var(--text-muted)", padding: 24 }}>
              <p style={{ fontSize: 12, marginBottom: 4 }}>Não foi possível gerar o preview</p>
              <button
                onClick={loadUePreview}
                style={{
                  marginTop: 8, padding: "5px 14px", borderRadius: "var(--radius-sm)",
                  border: "1px solid var(--border)", background: "var(--surface)",
                  fontSize: 11, cursor: "pointer", color: "var(--accent)",
                }}
              >
                Tentar novamente
              </button>
            </div>
          )}
        </div>
      </main>
    );
  }

  return (
    <main
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
        background: "var(--bg)",
      }}
    >
      {/* Nav de slides (tabs horizontais) */}
      <div style={{ position: "relative", flexShrink: 0 }}>
        <div
          style={{
            height: 41,
            display: "flex",
            alignItems: "stretch",
            borderBottom: "1px solid var(--border)",
            background: "var(--surface)",
            padding: "0 16px",
            overflowX: "auto",
          }}
        >
          {activeSlides.map((s, i) => (
            <button
              key={s.id}
              onClick={() => setSlideAtual(s.id)}
              style={{
                padding: "10px 14px",
                border: "none",
                background: "none",
                fontSize: 12,
                cursor: "pointer",
                whiteSpace: "nowrap",
                fontFamily: "var(--font-body)",
                fontWeight: slideAtual === s.id ? 600 : 400,
                color:
                  slideAtual === s.id ? "var(--accent)" : "var(--text-muted)",
                borderBottom: `2px solid ${slideAtual === s.id ? "var(--accent)" : "transparent"}`,
              }}
            >
              {i + 1}. {s.nome}
            </button>
          ))}
        </div>
        <div
          style={{
            position: "absolute",
            right: 0,
            top: 0,
            bottom: 1,
            width: 120,
            background:
              "linear-gradient(to right, transparent 0%, var(--surface) 85%)",
            pointerEvents: "none",
          }}
        />
      </div>

      {/* Área principal do preview */}
      <div
        style={{
          flex: 1,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "12px 16px",
          overflow: "auto",
        }}
      >
        {!slideAtual ? (
          <div style={{ textAlign: "center", color: "var(--text-muted)" }}>
            <p style={{ fontSize: 14 }}>
              Selecione um slide na coluna esquerda
            </p>
          </div>
        ) : (
          <div style={{ width: "100%", maxWidth: 1120 }}>
            {/* Header do slide */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 12,
              }}
            >
              <div>
                <span
                  style={{
                    fontSize: 15,
                    fontWeight: 600,
                    color: "var(--text)",
                  }}
                >
                  {slideInfo?.nome}
                </span>
                <span
                  style={{
                    fontSize: 12,
                    color: "var(--text-muted)",
                    marginLeft: 10,
                  }}
                >
                  {slideInfo?.descricao}
                </span>
              </div>
              {!isSpecial && (
                <div style={{ display: "flex", gap: 6 }}>
                  <button
                    onClick={() => exportSlideExcel(slideAtual)}
                    style={{
                      padding: "4px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--border)",
                      background: "var(--surface)",
                      fontSize: 11,
                      cursor: "pointer",
                      color: "var(--text-muted)",
                    }}
                  >
                    ↓ Excel
                  </button>
                  <button
                    style={{
                      padding: "4px 12px",
                      borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--accent)",
                      background: "var(--accent-soft)",
                      fontSize: 11,
                      cursor: "pointer",
                      color: "var(--accent)",
                      fontWeight: 600,
                    }}
                  >
                    ↓ Slide PPTX
                  </button>
                </div>
              )}
            </div>

            {/* Preview do slide — aspecto 16:9 */}
            <div
              style={{
                aspectRatio: "16/9",
                background: "var(--surface)",
                borderRadius: "var(--radius-lg)",
                border: "1px solid var(--border)",
                boxShadow: "var(--shadow)",
                overflow: "hidden",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                position: "relative",
              }}
            >
              {isSpecial ? (
                <SpecialSlide slideId={slideAtual} />
              ) : previewLoading ? (
                <div style={{ textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
                  <div className="slide-loading-logo-wrap">
                    <div className="slide-loading-ring" />
                    <img
                      src={logoSmall}
                      alt="Carregando"
                      style={{
                        width: 36,
                        height: 36,
                        borderRadius: 10,
                        objectFit: "contain",
                        position: "relative",
                        zIndex: 1,
                        animation: "slideLoadBreath 2s ease-in-out infinite",
                      }}
                    />
                  </div>
                  <p style={{ fontSize: 12, color: "var(--text-muted)" }}>Gerando preview do template…</p>
                  <style>{`
                    .slide-loading-logo-wrap {
                      position: relative;
                      width: 56px;
                      height: 56px;
                      display: flex;
                      align-items: center;
                      justify-content: center;
                    }
                    .slide-loading-ring {
                      position: absolute;
                      inset: 0;
                      border-radius: 50%;
                      border: 2px solid var(--border);
                      border-top-color: var(--accent);
                      animation: spin 1s linear infinite;
                    }
                    @keyframes slideLoadBreath {
                      0%, 100% { transform: scale(1); opacity: 0.85; }
                      50% { transform: scale(1.06); opacity: 1; }
                    }
                  `}</style>
                </div>
              ) : previewImage ? (
                <img
                  src={previewImage}
                  alt="Preview do slide"
                  style={{ width: "100%", height: "100%", objectFit: "contain" }}
                />
              ) : previewError ? (
                <div style={{ textAlign: "center", color: "var(--text-muted)", padding: 24 }}>
                  <p style={{ fontSize: 12, marginBottom: 4 }}>Não foi possível gerar o preview</p>
                  <p style={{ fontSize: 10, color: "var(--danger)" }}>{previewError}</p>
                  <button
                    onClick={() => loadPreview(slideAtual)}
                    style={{
                      marginTop: 8, padding: "5px 14px", borderRadius: "var(--radius-sm)",
                      border: "1px solid var(--border)", background: "var(--surface)",
                      fontSize: 11, cursor: "pointer", color: "var(--accent)",
                    }}
                  >
                    Tentar novamente
                  </button>
                </div>
              ) : (
                <p style={{ color: "var(--text-muted)", fontSize: 13 }}>
                  {dataReady ? "Selecione um slide para ver o preview" : "Carregando dados…"}
                </p>
              )}
            </div>

            {/* Template info */}
            {!isSpecial && (
              <p
                style={{
                  marginTop: 8,
                  fontSize: 11,
                  color: "var(--text-muted)",
                }}
              >
                Template:{" "}
                <code
                  style={{
                    fontFamily: "var(--font-mono)",
                    fontSize: 10,
                  }}
                >
                  {slideInfo?.template_file}
                </code>
                {slideInfo?.tem_grafico && " · contém gráfico"}
              </p>
            )}
          </div>
        )}
      </div>

      {/* Filmstrip */}
      <div style={{ position: "relative", flexShrink: 0 }}>
        <div
          style={{
            display: "flex",
            gap: 10,
            padding: "10px 16px",
            borderTop: "1px solid var(--border)",
            background: "var(--surface)",
            overflowX: "auto",
          }}
        >
          {activeSlides.map((s, i) => {
            const special = isSpecialSlide(s.id);
            const thumb = special ? null : previewCache[s.id];
            return (
              <div
                key={s.id}
                onClick={() => setSlideAtual(s.id)}
                style={{
                  width: 120,
                  flexShrink: 0,
                  cursor: "pointer",
                  borderRadius: "var(--radius-sm)",
                  border: `2px solid ${slideAtual === s.id ? "var(--accent)" : "var(--border)"}`,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    aspectRatio: "16/9",
                    background: "var(--bg)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    overflow: "hidden",
                  }}
                >
                  {special ? (
                    <div style={{ width: "100%", height: "100%", pointerEvents: "none" }}>
                      <SpecialSlide slideId={s.id} thumbnail />
                    </div>
                  ) : thumb ? (
                    <img
                      src={thumb}
                      alt={s.nome}
                      style={{ width: "100%", height: "100%", objectFit: "cover" }}
                    />
                  ) : (
                    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
                      <div style={{
                        width: 12, height: 12, border: "2px solid var(--border)",
                        borderTopColor: "var(--accent)", borderRadius: "50%",
                        animation: "spin 1s linear infinite",
                      }} />
                      <span style={{ fontSize: 8, color: "var(--text-muted)" }}>
                        {s.nome}
                      </span>
                    </div>
                  )}
                </div>
                <div
                  title={`${i + 1}. ${s.nome}`}
                  style={{
                    padding: "2px 4px",
                    textAlign: "center",
                    background:
                      slideAtual === s.id ? "var(--accent)" : "transparent",
                    fontSize: 9,
                    fontWeight: 600,
                    color: slideAtual === s.id ? "white" : "var(--text-muted)",
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                  }}
                >
                  {i + 1}. {s.nome}
                </div>
              </div>
            );
          })}
        </div>
        <div
          style={{
            position: "absolute",
            right: 0,
            top: 1,
            bottom: 0,
            width: 140,
            background:
              "linear-gradient(to right, transparent 0%, var(--surface) 85%)",
            pointerEvents: "none",
          }}
        />
      </div>
    </main>
  );
}
