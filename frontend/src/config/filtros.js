export const PRIMARY_SECTIONS = [
  {
    label: "Período",
    filters: [
      {
        key: "periodo",
        label: "Data de Contratação",
        type: "year_range",
        keys: { from: "periodo_de", to: "periodo_ate" },
      },
    ],
  },
  {
    label: "Unidade",
    filters: [
      { key: "uf", label: "UF" },
      { key: "ue_nome", label: "Unidade EMBRAPII" },
    ],
  },
  {
    label: "Contrato & Parceria",
    filters: [
      { key: "contrato", label: "Contrato" },
      { key: "parceiro", label: "Parceiro" },
      { key: "sebrae", label: "Sebrae" },
      { key: "sebrae_contrato", label: "Sebrae Contrato" },
    ],
  },
];

export const SECONDARY_SECTIONS = [
  {
    label: "Projeto",
    filters: [
      { key: "status", label: "Status" },
      { key: "tipo_projeto", label: "Tipo Projeto" },
      { key: "entregavel", label: "Entregável" },
    ],
  },
  {
    label: "Institucional & Financeiro",
    filters: [
      { key: "tipo_inst", label: "Tipo Instituição" },
      { key: "modalidade", label: "Modalidade" },
      { key: "parceria", label: "Parceria" },
    ],
  },
  {
    label: "Empresa",
    filters: [
      { key: "porte_empresa", label: "Porte" },
      { key: "empresa_regiao", label: "Região" },
    ],
  },
  {
    label: "Classificação",
    filters: [
      { key: "area_aplicacao", label: "Área Aplicação" },
      { key: "tech_hab", label: "Tec. Habilitadora" },
      { key: "bioeconomia", label: "Bioeconomia" },
      { key: "nib", label: "Nova Indústria Brasil" },
    ],
  },
];

export const FILTROS_CONFIG = [
  ...PRIMARY_SECTIONS.flatMap((s) => s.filters),
  ...SECONDARY_SECTIONS.flatMap((s) => s.filters),
];
