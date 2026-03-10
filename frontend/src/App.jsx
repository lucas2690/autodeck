import { useEffect } from "react";
import { useStore } from "./store";
import TopBar from "./components/TopBar";
import LeftPanel from "./components/LeftPanel";
import CenterPanel from "./components/CenterPanel";
import RightPanel from "./components/RightPanel";
import FilterPanel from "./components/FilterPanel";
import PresentationMode from "./components/PresentationMode";
import Toast from "./components/Toast";
import TutorialModal from "./components/TutorialModal";
import SplashScreen from "./components/SplashScreen";

export default function App() {
  const loadSummary = useStore((s) => s.loadSummary);
  const loadFilterOptions = useStore((s) => s.loadFilterOptions);
  const filtros = useStore((s) => s.filtros);
  const openPresentation = useStore((s) => s.openPresentation);
  const dataReady = useStore((s) => s.dataReady);
  const filterOptions = useStore((s) => s.filterOptions);

  useEffect(() => {
    loadFilterOptions();
  }, []);

  useEffect(() => {
    if (dataReady && Object.keys(filterOptions).length === 0) {
      loadFilterOptions();
    }
  }, [dataReady]);

  useEffect(() => {
    loadSummary();
  }, [filtros]);

  useEffect(() => {
    const handleF5 = (e) => {
      if (e.key === "F5") {
        e.preventDefault();
        openPresentation();
      }
    };
    window.addEventListener("keydown", handleF5);
    return () => window.removeEventListener("keydown", handleF5);
  }, [openPresentation]);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        height: "100vh",
        background: "var(--bg)",
        fontFamily: "var(--font-body)",
      }}
    >
      <TopBar />
      <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        <LeftPanel />
        <CenterPanel />
        <RightPanel />
      </div>
      <FilterPanel />
      <PresentationMode />
      <Toast />
      <TutorialModal />
      <SplashScreen />
    </div>
  );
}
