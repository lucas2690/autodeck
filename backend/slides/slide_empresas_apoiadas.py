import re
import pandas as pd
from datetime import datetime
from .base import SlideGenerator


CNAE_DIVISAO_SECAO = {}
for d in range(1, 4):    CNAE_DIVISAO_SECAO[d] = "A"
for d in range(5, 10):   CNAE_DIVISAO_SECAO[d] = "B"
for d in range(10, 34):  CNAE_DIVISAO_SECAO[d] = "C"
CNAE_DIVISAO_SECAO[35] = "D"
for d in range(36, 40):  CNAE_DIVISAO_SECAO[d] = "E"
for d in range(41, 44):  CNAE_DIVISAO_SECAO[d] = "F"
for d in range(45, 48):  CNAE_DIVISAO_SECAO[d] = "G"
for d in range(49, 54):  CNAE_DIVISAO_SECAO[d] = "H"
for d in range(55, 57):  CNAE_DIVISAO_SECAO[d] = "I"
for d in range(58, 64):  CNAE_DIVISAO_SECAO[d] = "J"
for d in range(64, 67):  CNAE_DIVISAO_SECAO[d] = "K"
CNAE_DIVISAO_SECAO[68] = "L"
for d in range(69, 76):  CNAE_DIVISAO_SECAO[d] = "M"
for d in range(77, 83):  CNAE_DIVISAO_SECAO[d] = "N"
CNAE_DIVISAO_SECAO[84] = "O"
CNAE_DIVISAO_SECAO[85] = "P"
for d in range(86, 89):  CNAE_DIVISAO_SECAO[d] = "Q"
for d in range(90, 94):  CNAE_DIVISAO_SECAO[d] = "R"
for d in range(94, 97):  CNAE_DIVISAO_SECAO[d] = "S"
CNAE_DIVISAO_SECAO[97] = "T"
CNAE_DIVISAO_SECAO[99] = "U"

SECAO_NOME = {
    "A": "Agricultura, Pecuária, Produção Florestal, Pesca e Aquicultura",
    "B": "Indústrias Extrativas",
    "C": "Indústrias De Transformação",
    "D": "Eletricidade e Gás",
    "E": "Água, Esgoto, Atividades De Gestão De Resíduos",
    "F": "Construção",
    "G": "Comércio; Reparação De Veículos",
    "H": "Transporte, Armazenagem e Correio",
    "I": "Alojamento e Alimentação",
    "J": "Informação E Comunicação",
    "K": "Atividades Financeiras",
    "L": "Atividades Imobiliárias",
    "M": "Atividades Profissionais, Científicas e Técnicas",
    "N": "Atividades Administrativas e Serviços Complementares",
    "O": "Administração Pública",
    "P": "Educação",
    "Q": "Saúde Humana e Serviços Sociais",
    "R": "Artes, Cultura, Esporte e Recreação",
    "S": "Outras Atividades de Serviços",
    "T": "Serviços Domésticos",
    "U": "Organismos Internacionais",
}

PORTES_ORDEM = ["Microempresa", "Pequena", "Média", "Grande"]
N_SECOES_TOP = 7


def _extrair_secao(cnae: str) -> str | None:
    if not isinstance(cnae, str):
        return None
    m = re.match(r"^(\d{2})", cnae)
    if not m:
        return None
    return CNAE_DIVISAO_SECAO.get(int(m.group(1)))


class SlideEmpresasApoiadas(SlideGenerator):
    id = "empresas_apoiadas"
    nome = "Empresas Apoiadas"
    template_file = "template_empresas_apoiadas.pptx"
    tem_grafico = True

    def _prepare(self):
        filtered = self._filtered_data()
        proj = filtered["projetos"]
        emp = filtered["empresas"].copy()

        emp["_secao"] = emp["empresa_cnae"].apply(_extrair_secao)
        emp["_secao_label"] = emp["_secao"].map(
            lambda s: f"({s}) {SECAO_NOME.get(s, '')}" if s else None
        )

        emp_unicas = emp.drop_duplicates("fk_cod_empresa")

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        return emp, emp_unicas, ano_min, ano_max

    def _compute(self) -> dict:
        emp, emp_unicas, ano_min, ano_max = self._get_prepared()

        n_empresas = len(emp_unicas)
        n_ufs = int(emp_unicas["empresa_uf"].dropna().nunique())
        n_municipios = "—"

        return {
            "periodo_titulo": f"{ano_min} A {ano_max}",
            "empresas": self._fmt_n(n_empresas),
            "ufs": str(n_ufs),
            "municipios": str(n_municipios),
        }

    def _compute_charts(self) -> dict:
        emp, emp_unicas, *_ = self._get_prepared()

        charts = {}

        # ── Por porte ─────────────────────────────────────────────────────────
        porte_empresas = emp_unicas["empresa_porte"].value_counts()
        porte_projetos = emp.groupby("empresa_porte")["cod_projeto"].nunique()

        cats_porte = list(reversed(PORTES_ORDEM))

        emp_vals = [int(porte_empresas.get(p, 0)) for p in cats_porte]
        emp_total = sum(emp_vals)
        emp_pcts = [round(v / emp_total, 4) if emp_total else 0 for v in emp_vals]

        proj_vals = [int(porte_projetos.get(p, 0)) for p in cats_porte]
        proj_total = sum(proj_vals)
        proj_pcts = [round(v / proj_total, 4) if proj_total else 0 for v in proj_vals]

        charts["chart_porte_empresas"] = {
            "categories": cats_porte,
            "series": [("%", emp_pcts)],
        }
        charts["chart_porte_empresas_valor"] = {
            "categories": cats_porte,
            "series": [("Nº de Empresas", emp_vals)],
        }
        charts["chart_porte_projetos"] = {
            "categories": cats_porte,
            "series": [("%", proj_pcts)],
        }
        charts["chart_porte_projetos_valor"] = {
            "categories": cats_porte,
            "series": [("Nº de Projetos", proj_vals)],
        }

        # ── Por seção industrial (top N) ──────────────────────────────────────
        secao_emp = (
            emp_unicas[emp_unicas["_secao"].notna()]
            .groupby("_secao_label")
            .size()
            .sort_values(ascending=False)
        )
        top_secoes = secao_emp.head(N_SECOES_TOP).index.tolist()

        secao_proj = (
            emp[emp["_secao_label"].isin(top_secoes)]
            .groupby("_secao_label")["cod_projeto"]
            .nunique()
        )

        cats_secao = top_secoes

        se_vals = [int(secao_emp.get(s, 0)) for s in cats_secao]
        se_total = sum(se_vals)
        se_pcts = [round(v / se_total, 4) if se_total else 0 for v in se_vals]

        sp_vals = [int(secao_proj.get(s, 0)) for s in cats_secao]
        sp_total = sum(sp_vals)
        sp_pcts = [round(v / sp_total, 4) if sp_total else 0 for v in sp_vals]

        charts["chart_secao_empresas"] = {
            "categories": cats_secao,
            "series": [("%", se_pcts)],
        }
        charts["chart_secao_empresas_valor"] = {
            "categories": cats_secao,
            "series": [("Nº de Empresas", se_vals)],
        }
        charts["chart_secao_projetos"] = {
            "categories": cats_secao,
            "series": [("%", sp_pcts)],
        }
        charts["chart_secao_projetos_valor"] = {
            "categories": cats_secao,
            "series": [("Nº de Projetos", sp_vals)],
        }

        return charts
