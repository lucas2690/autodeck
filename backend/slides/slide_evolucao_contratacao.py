import pandas as pd
from datetime import datetime
from .base import SlideGenerator


class SlideEvolucaoContratacao(SlideGenerator):
    id = "evolucao_contratacao"
    nome = "Evolução da Contratação de Projetos de PD&I"
    template_file = "template_evolucao_contratacao.pptx"
    tem_grafico = True

    CAGR_ANO_INICIO = 2020

    @staticmethod
    def _fmt_valor_mi(v_mi: int) -> str:
        """Formata valor em milhões: 'R$ 20 mi', 'R$ 1,6 bi'."""
        if v_mi >= 1000:
            bi = v_mi / 1000
            if bi == int(bi):
                return f"R$ {int(bi)} bi"
            return f"R$ {bi:.1f} bi".replace(".", ",")
        return f"R$ {v_mi} mi"

    def _build_yearly(self, proj: pd.DataFrame):
        c_total = self._col("vlr_nominal_total")

        proj = proj.copy()
        proj["_ano_contrato"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )

        valid_years = proj["_ano_contrato"].dropna()
        if valid_years.empty:
            return [], [], []

        ano_min = max(2014, int(valid_years.min()))
        ano_max = max(int(valid_years.max()), datetime.now().year)
        anos = list(range(ano_min, ano_max + 1))

        contratados = []
        valores_mi = []

        for ano in anos:
            p_ano = proj[proj["_ano_contrato"] == ano]
            contratados.append(len(p_ano))
            valores_mi.append(round(float(p_ano[c_total].sum()) / 1e6))

        return anos, contratados, valores_mi

    def _calc_cagr(self, valores_mi, anos):
        """Calcula CAGR (taxa composta de crescimento anual) a partir de CAGR_ANO_INICIO."""
        if not anos or self.CAGR_ANO_INICIO not in anos:
            return None, None, None

        idx_start = anos.index(self.CAGR_ANO_INICIO)
        val_start = valores_mi[idx_start]
        val_end = valores_mi[-1]
        n = anos[-1] - self.CAGR_ANO_INICIO

        if n <= 0 or val_start <= 0:
            return None, None, None

        cagr = (val_end / val_start) ** (1 / n) - 1
        return cagr, self.CAGR_ANO_INICIO, anos[-1]

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, contratados, valores_mi = self._build_yearly(proj)
        cagr, ano_ini, ano_fim = self._calc_cagr(valores_mi, anos)

        if cagr is not None:
            pct = round(cagr * 100)
            crescimento_txt = (
                f"Crescimento médio do valor investido de\n"
                f"{pct}% ao ano entre {ano_ini} e {ano_fim}"
            )
        else:
            crescimento_txt = ""

        result = {
            "crescimento_medio": crescimento_txt,
        }

        for i, ano in enumerate(anos):
            result[f"num_{i}"] = str(contratados[i])
            result[f"val_{i}"] = self._fmt_valor_mi(valores_mi[i])

        return result

    def _compute_charts(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]

        anos, contratados, valores_mi = self._build_yearly(proj)
        categorias = [str(a) for a in anos]

        return {
            "chart_numero_projetos": {
                "categories": categorias,
                "series": [
                    ("Número de projetos de PD&I contratados", contratados),
                ],
            },
            "chart_valor_investido": {
                "categories": categorias,
                "series": [
                    ("Valor total investido nos projetos", valores_mi),
                ],
            },
        }
