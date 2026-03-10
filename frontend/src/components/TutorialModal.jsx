import { useEffect, useRef } from "react";
import { useStore } from "../store";

export default function TutorialModal() {
  const open = useStore((s) => s.tutorialOpen);
  const close = useStore((s) => s.closeTutorial);
  const videoRef = useRef(null);

  useEffect(() => {
    if (!open) return;
    const onKey = (e) => {
      if (e.key === "Escape") close();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, close]);

  useEffect(() => {
    if (!open && videoRef.current) {
      videoRef.current.pause();
      videoRef.current.currentTime = 0;
    }
  }, [open]);

  if (!open) return null;

  return (
    <div
      onClick={close}
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 9995,
        background: "rgba(0, 0, 0, 0.70)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backdropFilter: "blur(4px)",
      }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        style={{
          width: "82vw",
          maxWidth: 960,
          background: "var(--surface)",
          borderRadius: "var(--radius-lg)",
          boxShadow: "0 24px 64px rgba(0,0,0,0.3)",
          overflow: "hidden",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {/* Header */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "14px 20px",
            borderBottom: "1px solid var(--border)",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <svg
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="var(--accent)"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <polygon points="23 7 16 12 23 17 23 7" />
              <rect x="1" y="5" width="15" height="14" rx="2" />
            </svg>
            <span
              style={{
                fontSize: 14,
                fontWeight: 600,
                color: "var(--text)",
                fontFamily: "var(--font-body)",
              }}
            >
              Tutorial
            </span>
            <span
              style={{
                fontSize: 11,
                color: "var(--text-muted)",
                fontFamily: "var(--font-body)",
              }}
            >
              Como utilizar o AutoDeck
            </span>
          </div>
          <button
            onClick={close}
            style={{
              width: 28,
              height: 28,
              borderRadius: "var(--radius-sm)",
              border: "1px solid var(--border)",
              background: "var(--surface)",
              display: "grid",
              placeItems: "center",
              cursor: "pointer",
              color: "var(--text-muted)",
              fontSize: 16,
              lineHeight: 1,
              fontFamily: "var(--font-body)",
            }}
          >
            ×
          </button>
        </div>

        {/* Video */}
        <div style={{ background: "#000" }}>
          <video
            ref={videoRef}
            src="autodeck://tutorial.mp4"
            controls
            autoPlay
            style={{
              width: "100%",
              display: "block",
              maxHeight: "70vh",
            }}
          />
        </div>
      </div>
    </div>
  );
}
