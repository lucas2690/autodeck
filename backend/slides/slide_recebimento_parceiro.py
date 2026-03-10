import pandas as pd
from datetime import datetime
from .base import SlideGenerator


class SlideRecebimentoParceiro(SlideGenerator):
    id = "recebimento_parceiro"
    nome = "Recebimento de Recursos por Parceiro"
    template_file = "template_recebimento_parceiro.pptx"
    tem_grafico = True

    PARCEIRO_ORDER = ["BNDES", "MCTI", "MDIC", "MEC", "MS", "Sebrae"]

    def _build_yearly_by_parceiro(self, proj: pd.DataFrame):
        c_embrapii = self._col("vlr_nominal_embrapii")
        c_sebrae = self._col("vlr_nominal_sebrae")

        proj = proj.copy()
        proj["_ano"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )

        valid = proj.dropna(subset=["_ano"])
        if valid.empty:
            return [], [], {}

        ano_min = max(2013, int(valid["_ano"].min()))
        ano_max = max(int(valid["_ano"].max()), datetime.now().year)
        anos = list(range(ano_min, ano_max + 1))

        parceiros_col = ["BNDES", "MCTI", "MDIC", "MEC", "MS"]

        dados = {}
        for parceiro in parceiros_col:
            vals = []
            for ano in anos:
                mask = (valid["_ano"] == ano) & (valid["fin_parceiro"] == parceiro)
                val = round(float(valid.loc[mask, c_embrapii].sum()), 2)
                vals.append(val)
            dados[parceiro] = vals

        vals_seb = []
        has_sebrae = "fin_sebrae" in valid.columns and c_sebrae in valid.columns
        for ano in anos:
            if has_sebrae:
                mask = (valid["_ano"] == ano) & (valid["fin_sebrae"] == "Sim")
                val = round(float(valid.loc[mask, c_sebrae].sum()), 2)
            else:
                val = 0.0
            vals_seb.append(val)
        dados["Sebrae"] = vals_seb

        return anos, self.PARCEIRO_ORDER, dados

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, *_ = self._build_yearly_by_parceiro(proj)
        periodo = f"{anos[0]} A {anos[-1]}" if anos else ""

        return {
            "periodo_titulo": periodo,
        }

    def _compute_charts(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, parceiros, dados = self._build_yearly_by_parceiro(proj)
        categorias = [str(a) for a in anos]

        series = [(p, dados[p]) for p in parceiros]

        totais = []
        for i in range(len(anos)):
            totais.append(sum(dados[p][i] for p in parceiros))

        series_pct = []
        for p in parceiros:
            pct_vals = []
            for i, total in enumerate(totais):
                pct_vals.append(round(dados[p][i] / total, 4) if total else 0)
            series_pct.append((p, pct_vals))

        return {
            "chart_recursos_empilhado": {
                "categories": categorias,
                "series": series,
            },
            "chart_recursos_percentual": {
                "categories": categorias,
                "series": series_pct,
                "number_format": "0%",
            },
        }
