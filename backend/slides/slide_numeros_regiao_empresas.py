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

REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sul", "Sudeste"]
REGIOES_KEY = {
    "Norte": "norte",
    "Nordeste": "nordeste",
    "Centro-Oeste": "centro_oeste",
    "Sul": "sul",
    "Sudeste": "sudeste",
}


class SlideNumerosRegiaoEmpresas(SlideGenerator):
    id = "numeros_regiao_empresas"
    nome = "Números Gerais por Região das Empresas"
    template_file = "template_numeros_regiao_empresas.pptx"
    tem_grafico = True

    @staticmethod
    def _fmt_valor_curto(v: float) -> str:
        if abs(v) >= 1e9:
            num = v / 1e9
            return f"{num:,.1f} bi".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(v) >= 1e6:
            num = v / 1e6
            return f"{num:,.1f} mi".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(v) >= 1e3:
            num = v / 1e3
            return f"{num:,.1f} mil".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{v:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def _fmt_pct(parte, total) -> str:
        if not total:
            return "0,0%"
        pct = parte / total * 100
        return f"{pct:,.1f}%".replace(".", ",")

    def _prepare(self):
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()
        emp = filtered["empresas"].copy()

        c_total = self._col("vlr_nominal_total")
        proj["_ue_regiao"] = proj["ue_uf"].map(UF_REGIAO)

        emp_val = emp.merge(
            proj[["cod_projeto", c_total, "_ue_regiao"]].drop_duplicates("cod_projeto"),
            on="cod_projeto", how="left",
        )
        n_emp_per_proj = emp_val.groupby("cod_projeto")["fk_cod_empresa"].transform("nunique")
        emp_val["_valor_share"] = emp_val[c_total] / n_emp_per_proj.replace(0, 1)

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        return proj, emp, emp_val, c_total, ano_min, ano_max

    def _compute(self) -> dict:
        proj, emp, emp_val, c_total, ano_min, ano_max = self._get_prepared()

        region_data = {}
        sum_emp = 0
        sum_proj = 0
        sum_valor = 0.0

        for regiao in REGIOES:
            key = REGIOES_KEY[regiao]

            r_emp = emp[emp["empresa_regiao"] == regiao]
            n_emp = int(r_emp["fk_cod_empresa"].nunique()) if len(r_emp) else 0

            r_proj_codigos = r_emp["cod_projeto"].unique()
            r_proj = proj[proj["cod_projeto"].isin(r_proj_codigos)]
            n_proj = len(r_proj)

            r_val = emp_val[emp_val["empresa_regiao"] == regiao].drop_duplicates(
                ["cod_projeto", "fk_cod_empresa"]
            )
            valor = float(r_val["_valor_share"].sum()) if len(r_val) else 0.0

            region_data[key] = (n_emp, n_proj, valor)
            sum_emp += n_emp
            sum_proj += n_proj
            sum_valor += valor

        total_emp = sum_emp
        total_proj = sum_proj
        total_valor = sum_valor
        total_proj_unique = int(emp["cod_projeto"].nunique()) if len(emp) else 0

        result = {
            "periodo_titulo": f"{ano_min} A {ano_max}",
            "rodape_empresas": f"Número de empresas brasileiras: {self._fmt_n(total_emp)}",
            "rodape_projetos": f"Número de projetos: {self._fmt_n(total_proj_unique)}",
            "rodape_valor": f"Valor total: R$ {self._fmt_valor_curto(total_valor)}",
        }

        for regiao in REGIOES:
            key = REGIOES_KEY[regiao]
            n_emp, n_proj, valor = region_data[key]

            result[f"{key}_empresas"] = self._fmt_n(n_emp)
            result[f"{key}_empresas_pct"] = self._fmt_pct(n_emp, total_emp)
            result[f"{key}_projetos"] = self._fmt_n(n_proj)
            result[f"{key}_projetos_pct"] = self._fmt_pct(n_proj, total_proj)
            result[f"{key}_valor"] = self._fmt_valor_curto(valor)
            result[f"{key}_valor_pct"] = self._fmt_pct(valor, total_valor)

            result[f"mapa_{key}"] = self._fmt_n(n_emp)
            result[f"mapa_{key}_pct"] = self._fmt_pct(n_emp, total_emp)

        return result

    def _compute_charts(self) -> dict:
        proj, emp, emp_val, c_total, *_ = self._get_prepared()
        charts = {}

        for regiao in REGIOES:
            key = REGIOES_KEY[regiao]

            r_emp = emp[emp["empresa_regiao"] == regiao]
            r_proj_codigos = r_emp["cod_projeto"].unique()
            r_proj = proj[proj["cod_projeto"].isin(r_proj_codigos)]

            ue_counts = (
                r_proj[r_proj["_ue_regiao"].notna()]
                .groupby("_ue_regiao")
                .size()
                .sort_values(ascending=False)
            )
            ue_counts = ue_counts[ue_counts > 0]

            cats = ue_counts.index.tolist()
            vals = [int(v) for v in ue_counts.values]
            total = sum(vals)
            pcts = [round(v / total, 4) if total else 0 for v in vals]

            charts[f"chart_{key}_proj"] = {
                "categories": cats,
                "series": [("%", pcts)],
            }
            charts[f"chart_{key}_proj_valor"] = {
                "categories": cats,
                "series": [("Nº de Projetos", vals)],
            }

        return charts
