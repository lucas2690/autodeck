import { useEffect, useState, useCallback } from "react";
import { useStore } from "../store";

const CheckIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
    <polyline points="22 4 12 14.01 9 11.01" />
  </svg>
);

const ErrorIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="10" />
    <line x1="15" y1="9" x2="9" y2="15" />
    <line x1="9" y1="9" x2="15" y2="15" />
  </svg>
);

const FolderIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
  </svg>
);

export default function Toast() {
  const toast = useStore((s) => s.toast);
  const clearToast = useStore((s) => s.clearToast);

  const [visible, setVisible] = useState(false);
  const [exiting, setExiting] = useState(false);

  const dismiss = useCallback(() => {
    setExiting(true);
    setTimeout(() => {
      setVisible(false);
      setExiting(false);
      clearToast();
    }, 250);
  }, [clearToast]);

  useEffect(() => {
    if (toast) {
      setVisible(true);
      setExiting(false);
    }
  }, [toast]);

  if (!visible || !toast) return null;

  const isError = toast.type === "error";

  const fileName = toast.path
    ? toast.path.split(/[/\\]/).pop()
    : null;

  return (
    <>
      {/* Backdrop */}
      <div
        onClick={dismiss}
        style={{
          position: "fixed",
          inset: 0,
          zIndex: 9990,
          background: "rgba(0,0,0,0.25)",
          backdropFilter: "blur(2px)",
          opacity: exiting ? 0 : 1,
          transition: "opacity 0.25s ease",
        }}
      />

      {/* Card */}
      <div
        style={{
          position: "fixed",
          top: "50%",
          left: "50%",
          transform: exiting
            ? "translate(-50%, -50%) scale(0.95)"
            : "translate(-50%, -50%) scale(1)",
          zIndex: 9991,
          background: "var(--surface)",
          borderRadius: 16,
          boxShadow: "0 20px 60px rgba(0,0,0,0.15), 0 4px 16px rgba(0,0,0,0.1)",
          width: 380,
          overflow: "hidden",
          opacity: exiting ? 0 : 1,
          transition: "opacity 0.25s ease, transform 0.25s ease",
          fontFamily: "var(--font-body)",
        }}
      >
        {/* Barra de cor no topo */}
        <div style={{
          height: 4,
          background: isError ? "var(--danger)" : "var(--success)",
        }} />

        <div style={{ padding: "24px 24px 20px" }}>
          {/* Ícone + Título */}
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
            <div style={{
              width: 36,
              height: 36,
              borderRadius: 10,
              background: isError ? "rgba(220,38,38,0.08)" : "rgba(22,163,74,0.08)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: isError ? "var(--danger)" : "var(--success)",
              flexShrink: 0,
            }}>
              {isError ? <ErrorIcon /> : <CheckIcon />}
            </div>
            <div>
              <p style={{
                fontSize: 15,
                fontWeight: 700,
                color: "var(--text)",
                margin: 0,
                lineHeight: 1.2,
              }}>
                {toast.title}
              </p>
              <p style={{
                fontSize: 12,
                color: "var(--text-muted)",
                margin: 0,
                marginTop: 2,
              }}>
                {toast.message}
              </p>
            </div>
          </div>

          {/* Detalhe do arquivo ou erro */}
          {(toast.path || toast.detail) && (
            <div style={{
              background: "var(--bg)",
              borderRadius: 8,
              padding: "10px 12px",
              marginBottom: 16,
              display: "flex",
              alignItems: "center",
              gap: 8,
            }}>
              {toast.path ? (
                <>
                  <FolderIcon />
                  <div style={{ minWidth: 0, flex: 1 }}>
                    <p style={{
                      fontSize: 12,
                      fontWeight: 600,
                      color: "var(--text)",
                      margin: 0,
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                    }}>
                      {fileName}
                    </p>
                    <p style={{
                      fontSize: 10,
                      color: "var(--text-muted)",
                      margin: 0,
                      marginTop: 1,
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                    }}>
                      {toast.path}
                    </p>
                  </div>
                </>
              ) : (
                <p style={{
                  fontSize: 11,
                  color: "var(--danger)",
                  margin: 0,
                  lineHeight: 1.5,
                  wordBreak: "break-word",
                }}>
                  {toast.detail}
                </p>
              )}
            </div>
          )}

          {/* Botões */}
          <div style={{ display: "flex", gap: 8, justifyContent: "flex-end" }}>
            {toast.path && toast.onOpen && (
              <button
                onClick={() => { toast.onOpen(); dismiss(); }}
                style={{
                  padding: "8px 20px",
                  borderRadius: 8,
                  border: "none",
                  background: "var(--accent)",
                  color: "#fff",
                  fontSize: 13,
                  fontWeight: 600,
                  cursor: "pointer",
                  fontFamily: "var(--font-body)",
                  display: "flex",
                  alignItems: "center",
                  gap: 6,
                }}
              >
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
                  <polyline points="15 3 21 3 21 9" />
                  <line x1="10" y1="14" x2="21" y2="3" />
                </svg>
                Abrir arquivo
              </button>
            )}
            <button
              onClick={dismiss}
              style={{
                padding: "8px 20px",
                borderRadius: 8,
                border: "1px solid var(--border)",
                background: "var(--surface)",
                color: "var(--text-muted)",
                fontSize: 13,
                fontWeight: 500,
                cursor: "pointer",
                fontFamily: "var(--font-body)",
              }}
            >
              {isError ? "OK" : "Fechar"}
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
