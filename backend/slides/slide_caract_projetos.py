import pandas as pd
from datetime import datetime
from .base import SlideGenerator


N_TOP_AREAS = 10


class SlideCaractProjetos(SlideGenerator):
    id = "caract_projetos"
    nome = "Características dos Projetos"
    template_file = "template_caract_projetos.pptx"
    tem_grafico = True

    def _prepare(self):
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        return proj, ano_min, ano_max

    def _compute(self) -> dict:
        proj, ano_min, ano_max = self._get_prepared()

        return {
            "periodo_titulo": f"{ano_min} A {ano_max}",
        }

    def _compute_charts(self) -> dict:
        proj, *_ = self._get_prepared()
        charts = {}

        tech = (
            proj[proj["cl_areaaplic_n1"].notna()]
            .groupby("cl_areaaplic_n1")["cod_projeto"]
            .nunique()
            .sort_values(ascending=False)
        )

        cats_tech = tech.index.tolist()
        tech_vals = [int(v) for v in tech.values]
        tech_total = sum(tech_vals)
        tech_pcts = [
            round(v / tech_total, 4) if tech_total else 0 for v in tech_vals
        ]

        charts["chart_tech_hab"] = {
            "categories": cats_tech,
            "series": [("%", tech_pcts)],
        }
        charts["chart_tech_hab_valor"] = {
            "categories": cats_tech,
            "series": [("Nº de Projetos", tech_vals)],
        }

        area = (
            proj[proj["cl_techab_n1"].notna()]
            .groupby("cl_techab_n1")["cod_projeto"]
            .nunique()
            .sort_values(ascending=False)
        )
        area = area[area >= 10].head(N_TOP_AREAS)

        cats_area = area.index.tolist()
        area_vals = [int(v) for v in area.values]
        area_total = sum(area_vals)
        area_pcts = [
            round(v / area_total, 4) if area_total else 0 for v in area_vals
        ]

        charts["chart_area_aplic"] = {
            "categories": cats_area,
            "series": [("%", area_pcts)],
        }
        charts["chart_area_aplic_valor"] = {
            "categories": cats_area,
            "series": [("Nº de Projetos", area_vals)],
        }

        return charts
