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


class SlideNumerosRegiao(SlideGenerator):
    id = "numeros_regiao"
    nome = "Números Gerais por Região"
    template_file = "template_numeros_regiao.pptx"
    tem_grafico = False

    @staticmethod
    def _fmt_valor_curto(v: float) -> str:
        """Formato curto: '205,9 mi' ou '2,3 bi'."""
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

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()
        emp = filtered["empresas"].copy()
        ue = filtered["ue"].copy()

        c_total = self._col("vlr_nominal_total")

        proj["_regiao"] = proj["ue_uf"].map(UF_REGIAO)
        emp = emp.merge(
            proj[["cod_projeto", "_regiao"]].drop_duplicates("cod_projeto"),
            on="cod_projeto", how="left",
        )

        col_uf_ue = "uf" if "uf" in ue.columns else "ue_uf"
        ue_ativas = ue.copy()
        if "status_credenciamento" in ue_ativas.columns:
            ue_ativas = ue_ativas[
                ue_ativas["status_credenciamento"].astype(str).str.strip().str.lower() == "ativo"
            ]
        ue_ativas["_regiao"] = ue_ativas[col_uf_ue].map(UF_REGIAO)

        total_proj = len(proj)
        total_emp = int(emp["fk_cod_empresa"].nunique()) if len(emp) else 0
        total_valor = float(proj[c_total].sum())
        total_ue = len(ue_ativas)

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        result = {
            "periodo_titulo": f"{ano_min} A {ano_max}",
        }

        for regiao in REGIOES:
            key = REGIOES_KEY[regiao]

            r_proj = proj[proj["_regiao"] == regiao]
            r_emp = emp[emp["_regiao"] == regiao]
            r_ue = ue_ativas[ue_ativas["_regiao"] == regiao]

            n_proj = len(r_proj)
            n_emp = int(r_emp["fk_cod_empresa"].nunique()) if len(r_emp) else 0
            valor = float(r_proj[c_total].sum())
            n_ue = len(r_ue)
            proj_por_ue = round(n_proj / n_ue) if n_ue else 0

            result[f"{key}_empresas"] = self._fmt_n(n_emp)
            result[f"{key}_empresas_pct"] = self._fmt_pct(n_emp, total_emp)
            result[f"{key}_projetos"] = self._fmt_n(n_proj)
            result[f"{key}_projetos_pct"] = self._fmt_pct(n_proj, total_proj)
            result[f"{key}_valor"] = self._fmt_valor_curto(valor)
            result[f"{key}_valor_pct"] = self._fmt_pct(valor, total_valor)
            result[f"{key}_proj_por_ue"] = f"{proj_por_ue} projetos por Unidade"
            result[f"{key}_unidades"] = str(n_ue)
            result[f"{key}_unidades_pct"] = self._fmt_pct(n_ue, total_ue)

        return result
