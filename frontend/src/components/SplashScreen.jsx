import { useState, useEffect, useRef } from "react";
import { useStore } from "../store";
import logo from "../assets/AutoDeck_96.png";

const MIN_DISPLAY_MS = 1800;

export default function SplashScreen() {
  const dataReady = useStore((s) => s.dataReady);
  const [visible, setVisible] = useState(true);
  const [fading, setFading] = useState(false);
  const mountTime = useRef(Date.now());

  useEffect(() => {
    if (!dataReady) return;

    const elapsed = Date.now() - mountTime.current;
    const remaining = Math.max(0, MIN_DISPLAY_MS - elapsed);

    const fadeTimer = setTimeout(() => {
      setFading(true);
      setTimeout(() => setVisible(false), 600);
    }, remaining);

    return () => clearTimeout(fadeTimer);
  }, [dataReady]);

  if (!visible) return null;

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 99999,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        background: "var(--bg)",
        opacity: fading ? 0 : 1,
        transition: "opacity 0.6s cubic-bezier(0.4, 0, 0.2, 1)",
        fontFamily: "var(--font-body)",
      }}
    >
      <div className="splash-logo-container">
        <div className="splash-glow" />
        <img
          src={logo}
          alt="AutoDeck"
          className="splash-logo"
          style={{
            width: 72,
            height: 72,
            borderRadius: 18,
            objectFit: "contain",
            position: "relative",
            zIndex: 1,
          }}
        />
      </div>

      <h1
        className="splash-title"
        style={{
          fontFamily: "var(--font-display)",
          fontSize: 32,
          fontWeight: 400,
          color: "var(--text)",
          letterSpacing: -0.5,
          marginTop: 20,
        }}
      >
        AutoDeck
      </h1>

      <span
        className="splash-subtitle"
        style={{
          fontSize: 10,
          fontWeight: 700,
          textTransform: "uppercase",
          letterSpacing: 2.5,
          color: "var(--text-muted)",
          opacity: 0.5,
          marginTop: 4,
        }}
      >
        EMBRAPII
      </span>

      <p
        className="splash-subtitle"
        style={{
          fontSize: 13,
          color: "var(--text-muted)",
          marginTop: 12,
          letterSpacing: 0.3,
        }}
      >
        Carregando dados
      </p>

      <div className="splash-dots" style={{ marginTop: 24, display: "flex", gap: 6 }}>
        <span className="splash-dot" style={{ animationDelay: "0s" }} />
        <span className="splash-dot" style={{ animationDelay: "0.15s" }} />
        <span className="splash-dot" style={{ animationDelay: "0.3s" }} />
      </div>

      <style>{splashStyles}</style>
    </div>
  );
}

const splashStyles = `
  .splash-logo-container {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .splash-glow {
    position: absolute;
    width: 120px;
    height: 120px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(27, 79, 216, 0.12) 0%, transparent 70%);
    animation: splashPulse 2.4s ease-in-out infinite;
  }

  .splash-logo {
    animation: splashLogoIn 0.8s cubic-bezier(0.16, 1, 0.3, 1) both,
               splashBreath 3s ease-in-out 0.8s infinite;
  }

  .splash-title {
    animation: splashFadeUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both;
  }

  .splash-subtitle {
    animation: splashFadeUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.35s both;
  }

  .splash-dots {
    animation: splashFadeUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.5s both;
  }

  .splash-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
    opacity: 0.3;
    animation: splashDotBounce 1.2s ease-in-out infinite both;
  }

  @keyframes splashLogoIn {
    from {
      opacity: 0;
      transform: scale(0.6);
    }
    to {
      opacity: 1;
      transform: scale(1);
    }
  }

  @keyframes splashBreath {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.04); }
  }

  @keyframes splashPulse {
    0%, 100% {
      transform: scale(0.8);
      opacity: 0.4;
    }
    50% {
      transform: scale(1.3);
      opacity: 0.8;
    }
  }

  @keyframes splashFadeUp {
    from {
      opacity: 0;
      transform: translateY(12px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes splashDotBounce {
    0%, 80%, 100% {
      opacity: 0.2;
      transform: scale(0.8);
    }
    40% {
      opacity: 1;
      transform: scale(1.2);
    }
  }
`;
