// Registro central de slides disponíveis no frontend.
// Adicione um objeto aqui para cada novo slide criado no backend.
//
// Exemplo:
// {
//   id:            "numeros_gerais",
//   nome:          "Números Gerais",
//   descricao:     "KPIs principais da rede",
//   icone:         "BarChart2",
//   grupo:         "Visão Geral",
//   template_file: "template_numeros_gerais.pptx",
//   tem_grafico:   false,
// },

export const SPECIAL_SLIDES = {
  __capa__: {
    id:        "__capa__",
    nome:      "Capa",
    descricao: "Slide de abertura da apresentação",
    icone:     "Image",
    grupo:     "Estrutura",
    especial:  true,
  },
  __metadados__: {
    id:        "__metadados__",
    nome:      "Metadados",
    descricao: "Fonte, atualização, filtros e parâmetros da apresentação",
    icone:     "ClipboardList",
    grupo:     "Estrutura",
    especial:  true,
  },
};

export function isSpecialSlide(id) {
  return id in SPECIAL_SLIDES;
}

export function getSlideById(id) {
  if (id in SPECIAL_SLIDES) return SPECIAL_SLIDES[id];
  return SLIDES.find((s) => s.id === id) ?? null;
}

export const SLIDES = [
  {
    id:            "projetos_pdi",
    nome:          "Projetos de PD&I",
    descricao:     "Panorama geral de projetos contratados, empresas e investimentos",
    icone:         "BarChart2",
    grupo:         "Visão Geral",
    template_file: "template_projetos_pdi.pptx",
    tem_grafico:   false,
  },
  {
    id:            "numeros_gerais",
    nome:          "Números Gerais",
    descricao:     "Evolução anual de projetos contratados, concluídos e valores",
    icone:         "TrendingUp",
    grupo:         "Visão Geral",
    template_file: "template_numeros_gerais.pptx",
    tem_grafico:   true,
  },
  {
    id:            "unidades_embrapii",
    nome:          "Unidades EMBRAPII",
    descricao:     "Unidades credenciadas, evolução, tipo de instituição e natureza pública/privada",
    icone:         "Building2",
    grupo:         "Visão Geral",
    template_file: "template_unidades_embrapii.pptx",
    tem_grafico:   true,
  },
  {
    id:            "unidades_brasil",
    nome:          "Unidades no Brasil",
    descricao:     "Mapa estático das unidades por região (apenas data de atualização)",
    icone:         "Map",
    grupo:         "Visão Geral",
    template_file: "template_unidades_brasil.pptx",
    tem_grafico:   false,
  },
  {
    id:            "numeros_regiao",
    nome:          "Números por Região",
    descricao:     "Empresas, projetos, valores e unidades por região do Brasil",
    icone:         "MapPin",
    grupo:         "Visão Geral",
    template_file: "template_numeros_regiao.pptx",
    tem_grafico:   false,
  },
  {
    id:            "empresas_apoiadas",
    nome:          "Empresas Apoiadas",
    descricao:     "Porte, seção industrial, UFs e municípios das empresas parceiras",
    icone:         "Building",
    grupo:         "Visão Geral",
    template_file: "template_empresas_apoiadas.pptx",
    tem_grafico:   true,
  },
  {
    id:            "caract_projetos",
    nome:          "Características dos Projetos",
    descricao:     "Tecnologia habilitadora e área de aplicação dos projetos",
    icone:         "BarChart3",
    grupo:         "Visão Geral",
    template_file: "template_caract_projetos.pptx",
    tem_grafico:   true,
  },
  {
    id:            "caract_projetos_valor",
    nome:          "Características dos Projetos (Valor)",
    descricao:     "Valor total (R$ milhões) por tecnologia habilitadora e área de aplicação",
    icone:         "DollarSign",
    grupo:         "Visão Geral",
    template_file: "template_caract_projetos_valor.pptx",
    tem_grafico:   true,
  },
  {
    id:            "numeros_regiao_empresas",
    nome:          "Números por Região das Empresas",
    descricao:     "Empresas, projetos e valores por região da empresa, com projetos por UE",
    icone:         "MapPin",
    grupo:         "Visão Geral",
    template_file: "template_numeros_regiao_empresas.pptx",
    tem_grafico:   true,
  },
  {
    id:            "recursos_humanos",
    nome:          "Recursos Humanos",
    descricao:     "Evolução de colaboradores, titulação e nível de escolaridade",
    icone:         "Users",
    grupo:         "Visão Geral",
    template_file: "template_recursos_humanos.pptx",
    tem_grafico:   true,
  },
  {
    id:            "evolucao_contratacao",
    nome:          "Evolução da Contratação",
    descricao:     "Evolução anual do nº de projetos contratados e valor investido (PD&I)",
    icone:         "TrendingUp",
    grupo:         "Visão Geral",
    template_file: "template_evolucao_contratacao.pptx",
    tem_grafico:   true,
  },
  {
    id:            "recebimento_recursos",
    nome:          "Recebimento de Recursos",
    descricao:     "Recursos recebidos por macrocontrato (BNDES, CG, Mover, PPI, Sebrae) por ano",
    icone:         "DollarSign",
    grupo:         "Visão Geral",
    template_file: "template_recebimento_recursos.pptx",
    tem_grafico:   true,
  },
  {
    id:            "projetos_nib",
    nome:          "Projetos Alinhados à NIB",
    descricao:     "Projetos alinhados à Nova Indústria Brasil por missão (nº de projetos e valor)",
    icone:         "Target",
    grupo:         "Visão Geral",
    template_file: "template_projetos_nib.pptx",
    tem_grafico:   false,
  },
  {
    id:            "brasil_mais_produtivo",
    nome:          "Brasil Mais Produtivo",
    descricao:     "Projetos do Brasil Mais Produtivo: evolução anual, porte e seção industrial das empresas",
    icone:         "Factory",
    grupo:         "Visão Geral",
    template_file: "template_brasil_mais_produtivo.pptx",
    tem_grafico:   true,
  },
  {
    id:            "recebimento_parceiro",
    nome:          "Recebimento de Recursos (Parceiro)",
    descricao:     "Recursos recebidos por parceiro (BNDES, MCTI, MDIC, MEC, MS, Sebrae) por ano",
    icone:         "DollarSign",
    grupo:         "Visão Geral",
    template_file: "template_recebimento_parceiro.pptx",
    tem_grafico:   true,
  },
  {
    id:            "caract_empresas_apoiadas",
    nome:          "Características Gerais das Empresas Apoiadas",
    descricao:     "Empresas por região, faixa de faturamento: nº de empresas, projetos e valor aportado",
    icone:         "Building",
    grupo:         "Visão Geral",
    template_file: "template_caract_empresas_apoiadas.pptx",
    tem_grafico:   true,
  },
  {
    id:            "centros_competencia",
    nome:          "Centros de Competência Embrapii",
    descricao:     "Mapa estático dos 9 Centros de Competência Embrapii no Brasil",
    icone:         "Map",
    grupo:         "Visão Geral",
    template_file: "template_centros_competencia.pptx",
    tem_grafico:   false,
  },
];

export const GRUPOS = [...new Set(SLIDES.map((s) => s.grupo))];
