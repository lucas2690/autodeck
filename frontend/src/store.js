import { create } from "zustand";
import { api } from "./api";
import { APRESENTACOES } from "./config/apresentacoes";
import { isSpecialSlide } from "./config/slides";

const INITIAL_AP = APRESENTACOES[0];

const DEFAULT_FILTROS = {
  periodo_de: "Todos",
  periodo_ate: "Todos",
  parceiro: "Todos",
  sebrae: "Todos",
  contrato: "Todos",
  sebrae_contrato: "Todos",
  uf: "Todos",
  ue_nome: "Todos",
  tipo_inst: "Todos",
  status: "Todos",
  modalidade: "Todos",
  parceria: "Todos",
  tipo_projeto: "Todos",
  area_aplicacao: "Todos",
  tech_hab: "Todos",
  porte_empresa: "Todos",
  empresa_regiao: "Todos",
  entregavel: "Todos",
  bioeconomia: "Todos",
  nib: "Todos",
};

export const useStore = create((set, get) => ({
  summary: null,
  loading: false,
  dataReady: false,
  error: null,
  filterOptions: {},
  lastRefreshAt: null,

  apresentacaoId: INITIAL_AP.id,
  apresentacaoFormato: INITIAL_AP.formato ?? "pptx",
  slidesAtivos: INITIAL_AP.slides_default,
  slideAtual: INITIAL_AP.slides_default[0] ?? null,

  ueList: [],
  selectedUeCodigo: null,
  uePreviewImage: null,
  uePreviewLoading: false,

  previewImage: null,
  previewLoading: false,
  previewError: null,
  previewCache: {},
  _previewAbort: 0,

  presentationMode: false,
  presentationIndex: 0,

  toast: null,
  tutorialOpen: false,

  filtros: { ...DEFAULT_FILTROS },
  filtersOpen: false,
  leftCollapsed: false,
  rightCollapsed: false,

  showToast: (toast) => set({ toast }),
  clearToast: () => set({ toast: null }),

  openTutorial: () => set({ tutorialOpen: true }),
  closeTutorial: () => set({ tutorialOpen: false }),

  toggleFilters: () => set((s) => ({ filtersOpen: !s.filtersOpen })),
  toggleLeftPanel: () => set((s) => ({ leftCollapsed: !s.leftCollapsed })),
  toggleRightPanel: () => set((s) => ({ rightCollapsed: !s.rightCollapsed })),

  openPresentation: () => set({ presentationMode: true, presentationIndex: 0 }),
  closePresentation: () => set({ presentationMode: false }),
  setPresentationIndex: (i) => set({ presentationIndex: i }),

  setFiltro: (key, value) =>
    set((s) => ({ filtros: { ...s.filtros, [key]: value } })),

  resetFiltros: () => set({ filtros: { ...DEFAULT_FILTROS } }),

  setSlideAtual: (id) => set({ slideAtual: id }),

  toggleSlide: (id) =>
    set((s) => ({
      slidesAtivos: s.slidesAtivos.includes(id)
        ? s.slidesAtivos.filter((x) => x !== id)
        : [...s.slidesAtivos, id],
    })),

  setSelectedUeCodigo: (codigo) => set({ selectedUeCodigo: codigo, uePreviewImage: null }),

  loadUeList: async () => {
    try {
      const res = await api.getUeList();
      const list = res.ue_list || [];
      const update = { ueList: list };
      if (list.length > 0 && !get().selectedUeCodigo) {
        update.selectedUeCodigo = list[0].codigo;
      }
      set(update);
    } catch (e) {
      console.warn("[AutoDeck] Falha ao carregar lista de UEs:", e.message);
    }
  },

  loadUePreview: async () => {
    const { selectedUeCodigo, filtros } = get();
    if (!selectedUeCodigo) return;
    set({ uePreviewLoading: true, uePreviewImage: null });
    try {
      const res = await api.previewRelatorioUe({
        ue_codigo: selectedUeCodigo,
        filtros,
      });
      if (get().selectedUeCodigo === selectedUeCodigo) {
        set({ uePreviewImage: res.image });
      }
    } catch (e) {
      console.warn("[AutoDeck] Erro no preview UE:", e.message);
    } finally {
      set({ uePreviewLoading: false });
    }
  },

  setApresentacao: (id, slidesDefault, formato) =>
    set({
      apresentacaoId: id,
      apresentacaoFormato: formato ?? "pptx",
      slidesAtivos: slidesDefault,
      slideAtual: slidesDefault[0] ?? null,
      selectedUeCodigo: null,
      uePreviewImage: null,
      uePreviewLoading: false,
    }),

  loadFilterOptions: async () => {
    try {
      const options = await api.getFilterOptions();
      set({ filterOptions: options });
    } catch (e) {
      console.warn("[AutoDeck] Falha ao carregar opções de filtro:", e.message);
    }
  },

  loadSummary: async () => {
    const { filtros } = get();
    set({ loading: true, error: null });
    try {
      const summary = await api.getSummary(filtros);
      set((s) => ({
        summary,
        dataReady: true,
        lastRefreshAt: s.lastRefreshAt ?? new Date(),
      }));
    } catch (e) {
      set({ error: e.message });
    } finally {
      set({ loading: false });
    }
  },

  refresh: async () => {
    set({ loading: true, error: null });
    try {
      await api.refresh();
      await get().loadFilterOptions();
      await get().loadSummary();
      set({ lastRefreshAt: new Date() });
    } catch (e) {
      set({ error: e.message });
    } finally {
      set({ loading: false });
    }
  },

  generatePptx: async () => {
    const { slidesAtivos, filtros, showToast } = get();
    const outputPath = await api.saveDialog({
      defaultPath: "apresentacao_embrapii.pptx",
      filters: [{ name: "PowerPoint", extensions: ["pptx"] }],
    });
    if (!outputPath) return;
    try {
      await api.generatePptx({
        slides: slidesAtivos.filter((id) => !isSpecialSlide(id)),
        filtros,
        output_path: outputPath,
      });
      showToast({
        type: "success",
        title: "Exportação concluída",
        message: "Apresentação PowerPoint gerada com sucesso.",
        path: outputPath,
        onOpen: () => api.openPath(outputPath),
      });
    } catch (e) {
      showToast({
        type: "error",
        title: "Erro na exportação",
        message: "Não foi possível exportar a apresentação.",
        detail: e.message,
      });
    }
  },

  generatePdf: async () => {
    const { slidesAtivos, filtros, showToast } = get();
    const outputPath = await api.saveDialog({
      defaultPath: "apresentacao_embrapii.pdf",
      filters: [{ name: "PDF", extensions: ["pdf"] }],
    });
    if (!outputPath) return;
    try {
      await api.generatePdf({
        slides: slidesAtivos.filter((id) => !isSpecialSlide(id)),
        filtros,
        output_path: outputPath,
      });
      showToast({
        type: "success",
        title: "PDF exportado",
        message: "Documento PDF gerado com sucesso.",
        path: outputPath,
        onOpen: () => api.openPath(outputPath),
      });
    } catch (e) {
      showToast({
        type: "error",
        title: "Erro na exportação",
        message: "Não foi possível exportar o PDF.",
        detail: e.message,
      });
    }
  },

  generateRelatorioUe: async () => {
    const { selectedUeCodigo, ueList, filtros, showToast } = get();
    if (!selectedUeCodigo) return;
    const ue = ueList.find((u) => u.codigo === selectedUeCodigo);
    const safeName = (ue?.nome || selectedUeCodigo).replace(/[/\\:*?"<>|]/g, "_");
    const outputPath = await api.saveDialog({
      defaultPath: `ficha_${safeName}.pdf`,
      filters: [{ name: "PDF", extensions: ["pdf"] }],
    });
    if (!outputPath) return;
    try {
      await api.generateRelatorioUe({
        ue_codigo: selectedUeCodigo,
        filtros,
        output_path: outputPath,
      });
      showToast({
        type: "success",
        title: "Ficha gerada",
        message: "Ficha da unidade exportada com sucesso.",
        path: outputPath,
        onOpen: () => api.openPath(outputPath),
      });
    } catch (e) {
      showToast({
        type: "error",
        title: "Erro na geração",
        message: "Não foi possível gerar a ficha.",
        detail: e.message,
      });
    }
  },

  exportSlideExcel: async (slideId) => {
    const { filtros } = get();
    const outputPath = await api.saveDialog({
      defaultPath: `dados_${slideId}.xlsx`,
      filters: [{ name: "Excel", extensions: ["xlsx"] }],
    });
    if (!outputPath) return;
    await api.exportSlideExcel({
      slide_id: slideId,
      filtros,
      output_path: outputPath,
    });
  },

  loadPreview: async (slideId) => {
    if (!slideId || isSpecialSlide(slideId)) return;
    const { filtros } = get();
    set({ previewLoading: true, previewError: null, previewImage: null });
    try {
      const res = await api.previewSlide({ slide_id: slideId, filtros });
      set((s) => ({
        previewImage: res.image,
        previewCache: { ...s.previewCache, [slideId]: res.image },
      }));
    } catch (e) {
      set({ previewError: e.message });
    } finally {
      set({ previewLoading: false });
    }
  },

  loadAllPreviews: async () => {
    const { slidesAtivos, slideAtual, filtros } = get();
    const batchId = Date.now();
    set({ previewCache: {}, _previewAbort: batchId });

    const ordered = [
      slideAtual,
      ...slidesAtivos.filter((id) => id !== slideAtual),
    ].filter((id) => id && !isSpecialSlide(id));

    for (const slideId of ordered) {
      if (get()._previewAbort !== batchId) return;
      try {
        const res = await api.previewSlide({ slide_id: slideId, filtros });
        if (get()._previewAbort !== batchId) return;
        set((s) => {
          const cache = { ...s.previewCache, [slideId]: res.image };
          const update = { previewCache: cache };
          if (slideId === get().slideAtual) {
            update.previewImage = res.image;
            update.previewLoading = false;
          }
          return update;
        });
      } catch {
        /* individual failures don't block the rest */
      }
    }
  },
}));
