import pandas as pd
from datetime import datetime
from .base import SlideGenerator


N_ANOS = 7

TITULACAO_ORDEM = [
    "Ensino Médio",
    "Nível Técnico",
    "Graduação",
    "Especialização",
    "Mestrado",
    "Doutorado",
    "Pós-Doutorado",
]

TITULACAO_RANK = {t: i for i, t in enumerate(TITULACAO_ORDEM)}

GRUPO_ESCOLARIDADE = {
    "Ensino Médio": "Nível Médio/Técnico",
    "Nível Técnico": "Nível Médio/Técnico",
    "Graduação": "Graduação",
    "Especialização": "Pós-Graduação",
    "Mestrado": "Pós-Graduação",
    "Doutorado": "Pós-Graduação",
    "Pós-Doutorado": "Pós-Graduação",
}

GRUPOS_ORDEM = ["Nível Médio/Técnico", "Graduação", "Pós-Graduação"]


class SlideRecursosHumanos(SlideGenerator):
    id = "recursos_humanos"
    nome = "Unidades Embrapii: Recursos Humanos"
    template_file = "template_recursos_humanos.pptx"
    tem_grafico = True

    @staticmethod
    def _fmt_pct_delta(atual, anterior):
        if not anterior:
            return ""
        pct = (atual - anterior) / anterior * 100
        sinal = "+" if pct >= 0 else ""
        return f"{sinal}{pct:.1f}%".replace(".", ",")

    @staticmethod
    def _fmt_pct(parte, total) -> str:
        if not total:
            return "0,0%"
        pct = parte / total * 100
        return f"{pct:,.1f}%".replace(".", ",")

    def _prepare(self):
        filtered = self._filtered_data()
        eq = filtered["equipe"].copy()

        eq["_dt_entrada"] = pd.to_datetime(eq["data_entrada"], errors="coerce")
        eq["_dt_saida"] = pd.to_datetime(eq["data_saida"], errors="coerce")
        eq["_ano_entrada"] = eq["_dt_entrada"].dt.year
        eq["_ano_saida"] = eq["_dt_saida"].dt.year
        eq["_tit_rank"] = eq["titulacao"].map(TITULACAO_RANK).fillna(-1)
        eq["_grupo"] = eq["titulacao"].map(GRUPO_ESCOLARIDADE).fillna("Graduação")

        ano_max = datetime.now().year
        anos = list(range(ano_max - N_ANOS + 1, ano_max + 1))

        return eq, anos

    def _active_people(self, eq, year):
        """Pessoas únicas ativas em determinado ano (mantém maior titulação)."""
        mask = (eq["_ano_entrada"] <= year) & (
            eq["_ano_saida"].isna() | (eq["_ano_saida"] >= year)
        )
        active = eq[mask].sort_values("_tit_rank", ascending=False)
        return active.drop_duplicates("co_pessoa")

    def _yearly_counts(self, eq, anos):
        yearly = {}
        for ano in anos:
            people = self._active_people(eq, ano)
            counts = {}
            for grupo in GRUPOS_ORDEM:
                counts[grupo] = int((people["_grupo"] == grupo).sum())
            counts["Total"] = len(people)
            yearly[ano] = counts
        return yearly

    def _compute(self) -> dict:
        eq, anos = self._get_prepared()
        yearly = self._yearly_counts(eq, anos)

        current = yearly[anos[-1]]
        total_ativos = current["Total"]
        pos_grad = current["Pós-Graduação"]

        return {
            "total_ativos": self._fmt_n(total_ativos),
            "pos_graduados": self._fmt_n(pos_grad),
            "pos_graduados_pct": self._fmt_pct(pos_grad, total_ativos),
        }

    def _compute_charts(self) -> dict:
        eq, anos = self._get_prepared()
        yearly = self._yearly_counts(eq, anos)
        charts = {}
        categorias = [str(a) for a in anos]

        medio_vals = [yearly[a]["Nível Médio/Técnico"] for a in anos]
        grad_vals = [yearly[a]["Graduação"] for a in anos]
        pos_vals = [yearly[a]["Pós-Graduação"] for a in anos]
        total_vals = [yearly[a]["Total"] for a in anos]

        charts["chart_evolucao"] = {
            "categories": categorias,
            "series": [
                ("Nível Médio/Técnico", medio_vals),
                ("Graduação", grad_vals),
                ("Pós-Graduação", pos_vals),
                ("Total", total_vals),
            ],
        }

        people = self._active_people(eq, anos[-1])

        cats_esc = []
        esc_vals = []
        for tit in TITULACAO_ORDEM:
            n = int((people["titulacao"] == tit).sum())
            cats_esc.append(tit)
            esc_vals.append(n)

        total = sum(esc_vals)
        esc_pcts = [round(v / total, 4) if total else 0 for v in esc_vals]

        charts["chart_escolaridade"] = {
            "categories": cats_esc,
            "series": [("%", esc_pcts)],
        }
        charts["chart_escolaridade_valor"] = {
            "categories": cats_esc,
            "series": [("Pessoal", esc_vals)],
        }

        return charts
