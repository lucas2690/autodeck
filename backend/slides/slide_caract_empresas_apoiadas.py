import pandas as pd
from datetime import datetime
from .base import SlideGenerator


UF_REGIAO = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte",
    "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste",
    "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MS": "Centro-Oeste",
    "MT": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

REGIOES_ORDEM = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]

FAIXAS_FATURAMENTO = [
    "Até R$360 mil",
    "Entre R$360 mil e R$4,8 mi",
    "Entre R$4,8 e R$300 mi",
    "Entre R$300 e R$800 mi",
    "Entre R$800 mi e R$2 bi",
    "Entre R$2 e R$10 bi",
    "Mais de R$10 bi",
]


class SlideCaractEmpresasApoiadas(SlideGenerator):
    id = "caract_empresas_apoiadas"
    nome = "Características Gerais das Empresas Apoiadas"
    template_file = "template_caract_empresas_apoiadas.pptx"
    tem_grafico = True

    def _prepare(self):
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()
        emp = filtered["empresas"].copy()

        emp_unicas = emp.drop_duplicates("fk_cod_empresa")

        c_total = self._col("vlr_nominal_total")
        emp_val = emp.merge(
            proj[["cod_projeto", c_total]].drop_duplicates("cod_projeto"),
            on="cod_projeto", how="left",
        )
        n_emp_per_proj = emp_val.groupby("cod_projeto")["fk_cod_empresa"].transform("nunique")
        emp_val["_valor_share"] = emp_val[c_total] / n_emp_per_proj.replace(0, 1)

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        return proj, emp, emp_unicas, emp_val, c_total, ano_min, ano_max

    def _compute(self) -> dict:
        proj, emp, emp_unicas, emp_val, c_total, ano_min, ano_max = self._get_prepared()

        n_empresas = len(emp_unicas)
        n_ufs = int(emp_unicas["empresa_uf"].dropna().nunique())

        n_municipios = "—"
        for col in ("empresa_municipio", "empresa_cidade"):
            if col in emp_unicas.columns:
                n_municipios = self._fmt_n(emp_unicas[col].dropna().nunique())
                break

        return {
            "periodo_titulo": f"{ano_min} A {ano_max}",
            "empresas": self._fmt_n(n_empresas),
            "ufs": str(n_ufs),
            "municipios": str(n_municipios),
        }

    def _compute_charts(self) -> dict:
        proj, emp, emp_unicas, emp_val, c_total, *_ = self._get_prepared()

        charts = {}

        # ── Empresas por Região ───────────────────────────────────────────
        if "empresa_regiao" in emp_unicas.columns:
            regiao_series = emp_unicas["empresa_regiao"]
        else:
            regiao_series = emp_unicas["empresa_uf"].map(UF_REGIAO)

        regiao_counts = regiao_series.value_counts()
        cats_regiao = [r for r in REGIOES_ORDEM if r in regiao_counts.index]

        reg_vals = [int(regiao_counts.get(r, 0)) for r in cats_regiao]
        reg_total = sum(reg_vals)
        reg_pcts = [round(v / reg_total, 4) if reg_total else 0 for v in reg_vals]

        charts["chart_regiao_empresas"] = {
            "categories": cats_regiao,
            "series": [("%", reg_pcts)],
        }
        charts["chart_regiao_empresas_valor"] = {
            "categories": cats_regiao,
            "series": [("Nº de Empresas", reg_vals)],
        }

        # ── Determinar faixas de faturamento presentes ────────────────────
        faixa_col = "empresa_faturamento_faixa"
        if faixa_col not in emp.columns:
            return charts

        faixas_validas = [f for f in FAIXAS_FATURAMENTO if f in emp[faixa_col].values]

        # ── Nº de Empresas por Faixa de Faturamento ──────────────────────
        faixa_empresas = emp_unicas[faixa_col].value_counts()

        fe_vals = [int(faixa_empresas.get(f, 0)) for f in faixas_validas]
        fe_total = sum(fe_vals)
        fe_pcts = [round(v / fe_total, 4) if fe_total else 0 for v in fe_vals]

        charts["chart_faixa_empresas"] = {
            "categories": faixas_validas,
            "series": [("%", fe_pcts)],
        }
        charts["chart_faixa_empresas_valor"] = {
            "categories": faixas_validas,
            "series": [("Nº de Empresas", fe_vals)],
        }

        # ── Nº de Projetos por Faixa de Faturamento ──────────────────────
        faixa_projetos = emp.groupby(faixa_col)["cod_projeto"].nunique()

        fp_vals = [int(faixa_projetos.get(f, 0)) for f in faixas_validas]
        fp_total = sum(fp_vals)
        fp_pcts = [round(v / fp_total, 4) if fp_total else 0 for v in fp_vals]

        charts["chart_faixa_projetos"] = {
            "categories": faixas_validas,
            "series": [("%", fp_pcts)],
        }
        charts["chart_faixa_projetos_valor"] = {
            "categories": faixas_validas,
            "series": [("Nº de Projetos", fp_vals)],
        }

        # ── Valor Aportado por Faixa de Faturamento (R$ milhões) ─────────
        faixa_valor = (
            emp_val.drop_duplicates(["cod_projeto", "fk_cod_empresa"])
            .groupby(faixa_col)["_valor_share"]
            .sum()
        )

        fv_vals = [round(faixa_valor.get(f, 0) / 1e6, 2) for f in faixas_validas]
        fv_total = sum(fv_vals)
        fv_pcts = [round(v / fv_total, 4) if fv_total else 0 for v in fv_vals]

        charts["chart_faixa_valor"] = {
            "categories": faixas_validas,
            "series": [("%", fv_pcts)],
        }
        charts["chart_faixa_valor_valor"] = {
            "categories": faixas_validas,
            "series": [("R$ milhões", fv_vals)],
        }

        return charts
