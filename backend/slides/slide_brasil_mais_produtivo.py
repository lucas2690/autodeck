import re
import pandas as pd
from datetime import datetime
from .base import SlideGenerator


BMP_MODALIDADE = "SEBRAE (ET)"
BMP_ANO_INICIO = 2023

PORTES_ORDEM = ["Microempresa", "Pequena", "Média", "Grande"]

CNAE_DIVISAO_SECAO = {}
for _d in range(1, 4):    CNAE_DIVISAO_SECAO[_d] = "A"
for _d in range(5, 10):   CNAE_DIVISAO_SECAO[_d] = "B"
for _d in range(10, 34):  CNAE_DIVISAO_SECAO[_d] = "C"
CNAE_DIVISAO_SECAO[35] = "D"
for _d in range(36, 40):  CNAE_DIVISAO_SECAO[_d] = "E"
for _d in range(41, 44):  CNAE_DIVISAO_SECAO[_d] = "F"
for _d in range(45, 48):  CNAE_DIVISAO_SECAO[_d] = "G"
for _d in range(49, 54):  CNAE_DIVISAO_SECAO[_d] = "H"
for _d in range(55, 57):  CNAE_DIVISAO_SECAO[_d] = "I"
for _d in range(58, 64):  CNAE_DIVISAO_SECAO[_d] = "J"
for _d in range(64, 67):  CNAE_DIVISAO_SECAO[_d] = "K"
CNAE_DIVISAO_SECAO[68] = "L"
for _d in range(69, 76):  CNAE_DIVISAO_SECAO[_d] = "M"
for _d in range(77, 83):  CNAE_DIVISAO_SECAO[_d] = "N"
CNAE_DIVISAO_SECAO[84] = "O"
CNAE_DIVISAO_SECAO[85] = "P"
for _d in range(86, 89):  CNAE_DIVISAO_SECAO[_d] = "Q"
for _d in range(90, 94):  CNAE_DIVISAO_SECAO[_d] = "R"
for _d in range(94, 97):  CNAE_DIVISAO_SECAO[_d] = "S"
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
    "M": "Atividades Profissionais, Científicas E Técnicas",
    "N": "Atividades Administrativas E Serviços Complementares",
    "O": "Administração Pública",
    "P": "Educação",
    "Q": "Saúde Humana e Serviços Sociais",
    "R": "Artes, Cultura, Esporte e Recreação",
    "S": "Outras Atividades De Serviços",
    "T": "Serviços Domésticos",
    "U": "Organismos Internacionais",
}

N_SECOES_TOP = 8


def _extrair_secao(cnae: str) -> str | None:
    if not isinstance(cnae, str):
        return None
    m = re.match(r"^(\d{2})", cnae)
    if not m:
        return None
    return CNAE_DIVISAO_SECAO.get(int(m.group(1)))


class SlideBrasilMaisProdutivo(SlideGenerator):
    id = "brasil_mais_produtivo"
    nome = "Brasil Mais Produtivo"
    template_file = "template_brasil_mais_produtivo.pptx"
    tem_grafico = True

    @staticmethod
    def _fmt_pct(v: float) -> str:
        return f"{v:,.1f}%".replace(".", ",")

    @staticmethod
    def _fmt_valor_curto(v: float) -> str:
        if abs(v) >= 1e9:
            txt = f"R${v / 1e9:,.2f} bi"
        elif abs(v) >= 1e6:
            txt = f"R${v / 1e6:,.0f} mi"
        elif abs(v) >= 1e3:
            txt = f"R${v / 1e3:,.1f} mil"
        else:
            txt = f"R${v:,.0f}"
        return txt.replace(",", "X").replace(".", ",").replace("X", ".")

    def _prepare(self):
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()
        emp = filtered["empresas"].copy()

        c_total = self._col("vlr_nominal_total")

        proj["_ano_contrato"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )

        ano_corte = BMP_ANO_INICIO
        periodo_de = self.filtros.get("periodo_de")
        if periodo_de and periodo_de != "Todos":
            ano_corte = max(ano_corte, int(periodo_de))

        mask = proj["_ano_contrato"] >= ano_corte
        periodo_ate = self.filtros.get("periodo_ate")
        if periodo_ate and periodo_ate != "Todos":
            mask = mask & (proj["_ano_contrato"] <= int(periodo_ate))

        proj_periodo = proj[mask].copy()

        total_portfolio = len(proj_periodo)
        valor_portfolio = float(proj_periodo[c_total].sum())

        bmp = proj_periodo[
            proj_periodo["fin_modalidade_financiamento"] == BMP_MODALIDADE
        ].copy()

        cod_bmp = bmp["cod_projeto"].unique()
        emp_bmp = emp[emp["cod_projeto"].isin(cod_bmp)].copy()

        emp_bmp["_secao"] = emp_bmp["empresa_cnae"].apply(_extrair_secao)
        emp_bmp["_secao_label"] = emp_bmp["_secao"].map(
            lambda s: f"({s}) {SECAO_NOME.get(s, s)}" if s else None
        )

        emp_unicas = emp_bmp.drop_duplicates("fk_cod_empresa")

        datas = bmp["_ano_contrato"].dropna()
        ano_min = int(datas.min()) if len(datas) else ano_corte
        ano_max = int(datas.max()) if len(datas) else datetime.now().year

        return (
            bmp, emp_bmp, emp_unicas, c_total,
            total_portfolio, valor_portfolio, ano_min, ano_max,
        )

    def _compute(self) -> dict:
        (
            bmp, _, emp_unicas, c_total,
            total_portfolio, valor_portfolio, ano_min, ano_max,
        ) = self._get_prepared()

        n_proj = len(bmp)
        valor_bmp = float(bmp[c_total].sum())
        n_empresas = len(emp_unicas)

        pct_portfolio = (
            round(n_proj / total_portfolio * 100, 1) if total_portfolio else 0
        )
        pct_valor = (
            round(valor_bmp / valor_portfolio * 100, 1) if valor_portfolio else 0
        )

        return {
            "periodo_titulo": f"{ano_min} a {ano_max}",
            "total_projetos": self._fmt_n(n_proj),
            "pct_portfolio": self._fmt_pct(pct_portfolio),
            "valor_total": self._fmt_valor_curto(valor_bmp),
            "pct_valor_total": self._fmt_pct(pct_valor),
            "total_empresas": self._fmt_n(n_empresas),
        }

    def _compute_charts(self) -> dict:
        (
            bmp, emp_bmp, emp_unicas, c_total,
            *_rest,
        ) = self._get_prepared()

        charts = {}

        # ── Evolução anual (projetos + valor) ──────────────────────────────
        anos = sorted(bmp["_ano_contrato"].dropna().unique())
        cats_ano = [str(int(a)) for a in anos]

        proj_por_ano = []
        valor_por_ano = []
        for ano in anos:
            sub = bmp[bmp["_ano_contrato"] == ano]
            proj_por_ano.append(len(sub))
            valor_por_ano.append(round(float(sub[c_total].sum()) / 1e6, 1))

        charts["chart_evolucao"] = {
            "categories": cats_ano,
            "series": [
                ("Projetos", proj_por_ano),
                ("Valor Total (IPCA - R$ milhões)", valor_por_ano),
            ],
        }

        # ── Empresas por porte ─────────────────────────────────────────────
        porte_counts = emp_unicas["empresa_porte"].value_counts()
        cats_porte = [p for p in PORTES_ORDEM if p in porte_counts.index]

        porte_vals = [int(porte_counts.get(p, 0)) for p in cats_porte]
        porte_total = sum(porte_vals)
        porte_pcts = [
            round(v / porte_total, 4) if porte_total else 0 for v in porte_vals
        ]

        charts["chart_porte"] = {
            "categories": cats_porte,
            "series": [("%", porte_pcts)],
        }
        charts["chart_porte_valor"] = {
            "categories": cats_porte,
            "series": [("Nº de Empresas", porte_vals)],
        }

        # ── Empresas por seção industrial (top N) ──────────────────────────
        secao_counts = (
            emp_unicas[emp_unicas["_secao"].notna()]
            .groupby("_secao_label")
            .size()
            .sort_values(ascending=False)
        )
        top_secoes = secao_counts.head(N_SECOES_TOP).index.tolist()

        se_vals = [int(secao_counts.get(s, 0)) for s in top_secoes]
        se_total = sum(se_vals)
        se_pcts = [
            round(v / se_total, 4) if se_total else 0 for v in se_vals
        ]

        charts["chart_secao"] = {
            "categories": top_secoes,
            "series": [("%", se_pcts)],
        }
        charts["chart_secao_valor"] = {
            "categories": top_secoes,
            "series": [("Nº de Empresas", se_vals)],
        }

        return charts
