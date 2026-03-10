import pandas as pd
from datetime import datetime
from .base import SlideGenerator


N_TOP_AREAS = 10
COL_VALOR = "vlr_nominal_total"
CHART_VALOR_NAMES = ("chart_tech_hab_valor", "chart_area_aplic_valor")


class SlideCaractProjetosValor(SlideGenerator):
    id = "caract_projetos_valor"
    nome = "Características dos Projetos (Valor)"
    template_file = "template_caract_projetos_valor.pptx"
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

        if COL_VALOR not in proj.columns:
            return charts

        tech = (
            proj[proj["cl_techab_n1"].notna()]
            .groupby("cl_techab_n1")[COL_VALOR]
            .sum()
            .sort_values(ascending=False)
        )

        cats_tech = tech.index.tolist()
        tech_vals = [float(v) for v in tech.values]
        tech_total = sum(tech_vals)
        tech_pcts = [
            round(v / tech_total, 4) if tech_total else 0 for v in tech_vals
        ]
        tech_milhoes = [round(v / 1e6, 0) for v in tech_vals]

        charts["chart_tech_hab"] = {
            "categories": cats_tech,
            "series": [("%", tech_pcts)],
        }
        charts["chart_tech_hab_valor"] = {
            "categories": cats_tech,
            "series": [("R$ milhões", tech_milhoes)],
        }

        area_count = (
            proj[proj["cl_areaaplic_n1"].notna()]
            .groupby("cl_areaaplic_n1")["cod_projeto"]
            .nunique()
        )
        area_ok = area_count[area_count >= 10].index.tolist()[:N_TOP_AREAS]

        area = (
            proj[
                proj["cl_areaaplic_n1"].notna()
                & proj["cl_areaaplic_n1"].isin(area_ok)
            ]
            .groupby("cl_areaaplic_n1")[COL_VALOR]
            .sum()
            .sort_values(ascending=False)
        )

        cats_area = area.index.tolist()
        area_vals = [float(v) for v in area.values]
        area_total = sum(area_vals)
        area_pcts = [
            round(v / area_total, 4) if area_total else 0 for v in area_vals
        ]
        area_milhoes = [round(v / 1e6, 0) for v in area_vals]

        charts["chart_area_aplic"] = {
            "categories": cats_area,
            "series": [("%", area_pcts)],
        }
        charts["chart_area_aplic_valor"] = {
            "categories": cats_area,
            "series": [("R$ milhões", area_milhoes)],
        }

        return charts

    def _fill_chart_shapes(self, shapes, charts: dict):
        """Preenche gráficos e aplica formato R$ milhões no eixo dos gráficos de valor."""
        super()._fill_chart_shapes(shapes, charts)
        self._apply_valor_axis_format(shapes)

    @staticmethod
    def _apply_valor_axis_format(shapes):
        """Define formato do eixo de valores como R$ #,##0 nos gráficos *_valor."""
        for shape in shapes:
            if shape.shape_type == 6:  # GROUP
                SlideCaractProjetosValor._apply_valor_axis_format(shape.shapes)
                continue
            if shape.name not in CHART_VALOR_NAMES or not getattr(shape, "has_chart", False):
                continue
            try:
                chart = shape.chart
                vax = getattr(chart, "value_axis", None)
                if vax is not None:
                    tl = vax.tick_labels
                    tl.number_format = 'R$ #,##0'
                    tl.number_format_is_linked = False
                    if getattr(vax, "axis_title", None) is not None:
                        tf = vax.axis_title.text_frame
                        if tf.paragraphs:
                            tf.paragraphs[0].text = "R$ milhões"
            except Exception:
                pass
