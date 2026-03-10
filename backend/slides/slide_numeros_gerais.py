import pandas as pd
from datetime import datetime
from .base import SlideGenerator


class SlideNumerosGerais(SlideGenerator):
    id = "numeros_gerais"
    nome = "Números Gerais"
    template_file = "template_numeros_gerais.pptx"
    tem_grafico = True

    N_ANOS = 7

    @staticmethod
    def _fmt_pct(atual, anterior):
        if not anterior:
            return ""
        pct = (atual - anterior) / anterior * 100
        sinal = "+" if pct >= 0 else ""
        return f"{sinal}{pct:.1f}%".replace(".", ",")

    def _build_yearly(self, proj: pd.DataFrame):
        c_total = self._col("vlr_nominal_total")

        proj = proj.copy()
        proj["_ano_contrato"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )
        if "dt_termino" in proj.columns:
            proj["_ano_termino"] = (
                pd.to_datetime(proj["dt_termino"], errors="coerce").dt.year
            )
        else:
            proj["_ano_termino"] = pd.Series(dtype="float64")

        valid_years = proj["_ano_contrato"].dropna()
        if valid_years.empty:
            return [], [], [], []

        ano_max = max(int(valid_years.max()), datetime.now().year)
        anos = list(range(ano_max - self.N_ANOS + 1, ano_max + 1))

        proj_concl = proj[proj["proj_status"].isin(["Concluído", "Encerrado"])]

        contratados = []
        concluidos = []
        valores = []

        for ano in anos:
            p_ano = proj[proj["_ano_contrato"] == ano]
            contratados.append(len(p_ano))
            valores.append(round(float(p_ano[c_total].sum()) / 1e6))

            c_ano = proj_concl[proj_concl["_ano_termino"] == ano]
            concluidos.append(len(c_ano))

        return anos, contratados, concluidos, valores

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, contratados, concluidos, valores = self._build_yearly(proj)
        if not anos:
            return {"data_atualizacao": "Sem dados para o filtro selecionado"}

        result = {}

        for i in range(1, len(anos)):
            result[f"pct_contratados_{i}"] = self._fmt_pct(contratados[i], contratados[i - 1])
            result[f"pct_concluidos_{i}"] = self._fmt_pct(concluidos[i], concluidos[i - 1])
            result[f"pct_valores_{i}"] = self._fmt_pct(valores[i], valores[i - 1])

        return result

    def _compute_charts(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, contratados, concluidos, valores = self._build_yearly(proj)
        categorias = [str(a) for a in anos]

        return {
            "chart_contratados": {
                "categories": categorias,
                "series": [("Projetos Contratados", contratados)],
            },
            "chart_concluidos": {
                "categories": categorias,
                "series": [("Projetos Concluídos", concluidos)],
            },
            "chart_valores": {
                "categories": categorias,
                "series": [("Valor Total (R$ milhões)", valores)],
            },
        }
