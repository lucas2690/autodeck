import pandas as pd
from datetime import datetime
from .base import SlideGenerator


class SlideRecebimentoRecursos(SlideGenerator):
    id = "recebimento_recursos"
    nome = "Recebimento de Recursos"
    template_file = "template_recebimento_recursos.pptx"
    tem_grafico = True

    MACRO_COL = "fin_macro_contrato"
    MACRO_ORDER = [
        "BNDES",
        "Contrato de Gestão",
        "Mover",
        "PPI",
        "Sebrae",
        "A Receber",
    ]

    def _build_yearly_by_macro(self, proj: pd.DataFrame):
        c_valor = self._col("vlr_nominal_embrapii")

        proj = proj.copy()
        proj["_ano"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )

        if self.MACRO_COL in proj.columns:
            proj["_macro"] = proj[self.MACRO_COL].fillna("Outros")
        else:
            proj["_macro"] = "Outros"

        valid = proj.dropna(subset=["_ano"])
        if valid.empty:
            return [], [], {}, []

        ano_min = max(2013, int(valid["_ano"].min()))
        ano_max = max(int(valid["_ano"].max()), datetime.now().year)
        anos = list(range(ano_min, ano_max + 1))

        macros_presentes = valid["_macro"].unique().tolist()
        macros = [m for m in self.MACRO_ORDER if m in macros_presentes]
        extras = sorted(set(macros_presentes) - set(self.MACRO_ORDER))
        macros = macros + extras

        dados = {}
        for macro in macros:
            vals = []
            for ano in anos:
                mask = (valid["_ano"] == ano) & (valid["_macro"] == macro)
                val = round(float(valid.loc[mask, c_valor].sum()) / 1e6, 1)
                vals.append(val)
            dados[macro] = vals

        totais = []
        for i in range(len(anos)):
            totais.append(round(sum(dados[m][i] for m in macros), 1))

        return anos, macros, dados, totais

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, macros, dados, totais = self._build_yearly_by_macro(proj)

        periodo = f"{anos[0]} a {anos[-1]}" if anos else ""

        return {
            "periodo_titulo": periodo,
        }

    def _compute_charts(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, macros, dados, totais = self._build_yearly_by_macro(proj)
        categorias = [str(a) for a in anos]

        series_por_macro = [(macro, dados[macro]) for macro in macros]

        series_pct = []
        for macro in macros:
            pct_vals = []
            for i, total in enumerate(totais):
                pct_vals.append(round(dados[macro][i] / total, 4) if total else 0)
            series_pct.append((macro, pct_vals))

        return {
            "chart_recursos_empilhado": {
                "categories": categorias,
                "series": series_por_macro,
            },
            "chart_recursos_total": {
                "categories": categorias,
                "series": [("Total", totais)],
            },
            "chart_recursos_percentual": {
                "categories": categorias,
                "series": series_pct,
                "number_format": "0%",
            },
        }
