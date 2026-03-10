import { useState, useEffect, useCallback, useRef, useMemo } from "react";
import { useStore } from "../store";
import { getSlideById, isSpecialSlide } from "../config/slides";
import SpecialSlide from "./SpecialSlide";

export default function PresentationMode() {
  const presentationMode = useStore((s) => s.presentationMode);
  const presentationIndex = useStore((s) => s.presentationIndex);
  const setPresentationIndex = useStore((s) => s.setPresentationIndex);
  const closePresentation = useStore((s) => s.closePresentation);
  const slidesAtivos = useStore((s) => s.slidesAtivos);
  const previewCache = useStore((s) => s.previewCache);
  const loadPreview = useStore((s) => s.loadPreview);

  const containerRef = useRef(null);

  const activeSlides = useMemo(
    () => slidesAtivos.map(getSlideById).filter(Boolean),
    [slidesAtivos]
  );

  const total = activeSlides.length;
  const currentSlide = activeSlides[presentationIndex];
  const isSpecial = currentSlide ? isSpecialSlide(currentSlide.id) : false;
  const currentImage = currentSlide && !isSpecial ? previewCache[currentSlide.id] : null;

  const goNext = useCallback(() => {
    setPresentationIndex(Math.min(presentationIndex + 1, total - 1));
  }, [presentationIndex, total, setPresentationIndex]);

  const goPrev = useCallback(() => {
    setPresentationIndex(Math.max(presentationIndex - 1, 0));
  }, [presentationIndex, setPresentationIndex]);

  useEffect(() => {
    if (!presentationMode) return;

    const handleKey = (e) => {
      switch (e.key) {
        case "ArrowRight":
        case "ArrowDown":
        case " ":
          e.preventDefault();
          goNext();
          break;
        case "ArrowLeft":
        case "ArrowUp":
          e.preventDefault();
          goPrev();
          break;
        case "Escape":
          e.preventDefault();
          closePresentation();
          break;
        case "Home":
          e.preventDefault();
          setPresentationIndex(0);
          break;
        case "End":
          e.preventDefault();
          setPresentationIndex(total - 1);
          break;
      }
    };

    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [presentationMode, goNext, goPrev, closePresentation, setPresentationIndex, total]);

  useEffect(() => {
    if (!presentationMode || !currentSlide || isSpecial) return;
    if (!previewCache[currentSlide.id]) {
      loadPreview(currentSlide.id);
    }
  }, [presentationMode, currentSlide, isSpecial, previewCache, loadPreview]);

  const [hovered, setHovered] = useHover();

  if (!presentationMode || total === 0) return null;

  return (
    <div
      ref={containerRef}
      onMouseMove={() => setHovered(true)}
      onClick={(e) => {
        if (e.target === containerRef.current || e.target.dataset.slideArea) {
          const rect = containerRef.current.getBoundingClientRect();
          const x = e.clientX - rect.left;
          if (x > rect.width / 2) goNext();
          else goPrev();
        }
      }}
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 9999,
        background: "#ffffff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        cursor: "none",
      }}
    >
      {/* Slide content */}
      <div
        data-slide-area="true"
        style={{
          flex: 1,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          width: "100%",
          padding: isSpecial ? 0 : 24,
          cursor: hovered ? "default" : "none",
        }}
      >
        {isSpecial ? (
          <div
            data-slide-area="true"
            style={{ width: "100%", height: "100%", pointerEvents: "none" }}
          >
            <SpecialSlide slideId={currentSlide.id} />
          </div>
        ) : currentImage ? (
          <img
            data-slide-area="true"
            src={currentImage}
            alt={currentSlide?.nome}
            style={{
              maxWidth: "100%",
              maxHeight: "100%",
              objectFit: "contain",
              userSelect: "none",
              pointerEvents: "none",
            }}
            draggable={false}
          />
        ) : (
          <div style={{ color: "#999", fontSize: 16 }}>
            <div
              style={{
                fontSize: 28,
                marginBottom: 8,
                animation: "spin 1s linear infinite",
                display: "inline-block",
              }}
            >
              ⟳
            </div>
            <p>Carregando slide…</p>
          </div>
        )}
      </div>

      {/* Bottom bar */}
      <div
        style={{
          position: "fixed",
          bottom: 0,
          left: 0,
          right: 0,
          height: 56,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 16,
          background: "rgba(0,0,0,0.7)",
          backdropFilter: "blur(8px)",
          opacity: hovered ? 1 : 0,
          transition: "opacity 0.3s ease",
          pointerEvents: hovered ? "auto" : "none",
        }}
      >
        <button
          onClick={(e) => { e.stopPropagation(); closePresentation(); }}
          title="Sair (Esc)"
          style={navBtnStyle}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>

        <button
          onClick={(e) => { e.stopPropagation(); goPrev(); }}
          disabled={presentationIndex === 0}
          title="Anterior (←)"
          style={{ ...navBtnStyle, opacity: presentationIndex === 0 ? 0.3 : 1 }}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="15 18 9 12 15 6" />
          </svg>
        </button>

        <span
          style={{
            color: "#fff",
            fontSize: 13,
            fontFamily: "var(--font-body)",
            fontWeight: 500,
            minWidth: 60,
            textAlign: "center",
            userSelect: "none",
          }}
        >
          {presentationIndex + 1} / {total}
        </span>

        <button
          onClick={(e) => { e.stopPropagation(); goNext(); }}
          disabled={presentationIndex === total - 1}
          title="Próximo (→)"
          style={{ ...navBtnStyle, opacity: presentationIndex === total - 1 ? 0.3 : 1 }}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="9 18 15 12 9 6" />
          </svg>
        </button>
      </div>
    </div>
  );
}

const navBtnStyle = {
  width: 40,
  height: 40,
  borderRadius: 8,
  border: "none",
  background: "rgba(255,255,255,0.15)",
  color: "#fff",
  display: "grid",
  placeItems: "center",
  cursor: "pointer",
  transition: "background 0.15s",
};

function useHover(timeout = 2500) {
  const [hovered, setHoveredRaw] = useState(true);
  const timer = useRef(null);

  const setHovered = useCallback((val) => {
    setHoveredRaw(val);
    if (val) {
      clearTimeout(timer.current);
      timer.current = setTimeout(() => setHoveredRaw(false), timeout);
    }
  }, [timeout]);

  useEffect(() => {
    setHovered(true);
    return () => clearTimeout(timer.current);
  }, []);

  return [hovered, setHovered];
}
