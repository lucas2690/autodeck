const call = async (action, params = {}) => {
  const result = await window.autodeck.call({ action, ...params });
  if (result.error) throw new Error(result.error);
  return result;
};

export const api = {
  ping: () => call("ping"),
  refresh: () => call("refresh"),
  getFilterOptions: () => call("get_filter_options"),
  getSummary: (filtros) => call("get_summary", { filtros }),
  listSlides: () => call("list_slides"),
  generatePptx: (p) => call("generate_pptx", p),
  generatePdf: (p) => call("generate_pdf", p),
  getUeList: () => call("get_ue_list"),
  previewRelatorioUe: (p) => call("preview_relatorio_ue", p),
  generateRelatorioUe: (p) => call("generate_relatorio_ue", p),
  exportSlideExcel: (p) => call("export_slide_excel", p),
  previewSlide: (p) => call("preview_slide", p),
  saveDialog: (opts) => window.autodeck.saveDialog(opts),
  messageDialog: (opts) => window.autodeck.messageDialog(opts),
  openPath: (p) => window.autodeck.openPath(p),
};
