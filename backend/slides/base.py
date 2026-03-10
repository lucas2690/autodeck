import re
from abc import ABC, abstractmethod
from datetime import datetime

import pandas as pd
from pathlib import Path
from pptx import Presentation

from paths import TEMPLATES_DIR, OUTPUT_DIR
from filters import apply_filtros


class SlideGenerator(ABC):
    id: str = ""
    nome: str = ""
    template_file: str = ""
    tem_grafico: bool = False

    def __init__(self, data: dict, filtros: dict):
        self.data = data
        self.filtros = filtros
        self._cache = None
        self._filtered_cache = None
        self._prepared_cache = None

    # ── Helpers comuns ──────────────────────────────────────────────────────

    def _filtered_data(self) -> dict:
        if self._filtered_cache is None:
            self._filtered_cache = apply_filtros(self.data, self.filtros)
        return self._filtered_cache

    def _col(self, base_nominal: str) -> str:
        """Retorna coluna IPCA se disponível, senão nominal."""
        ipca = base_nominal.replace("vlr_nominal_", "vlr_ipca_")
        if ipca in self.data["projetos"].columns:
            return ipca
        return base_nominal

    @staticmethod
    def _fmt_n(v) -> str:
        """Formata número inteiro no padrão pt-BR: 3.933"""
        return f"{int(v):,}".replace(",", ".")

    @staticmethod
    def _build_data_atualizacao() -> str:
        return (
            f"Data de atualização dos dados: "
            f"{datetime.now().strftime('%d/%m/%Y')}  |  "
            f"Fonte: SRInfo; Valores atualizados pelo IPCA"
        )

    # ── Prepare com cache ──────────────────────────────────────────────────

    def _prepare(self):
        return None

    def _get_prepared(self):
        if self._prepared_cache is None:
            self._prepared_cache = self._prepare()
        return self._prepared_cache

    # ── Compute ────────────────────────────────────────────────────────────

    def compute(self) -> dict:
        if self._cache is None:
            result = self._compute()
            result.setdefault("data_atualizacao", self._build_data_atualizacao())
            self._cache = result
        return self._cache

    @abstractmethod
    def _compute(self) -> dict:
        """Retorna dict { shape_name: valor_str } para preencher o template."""
        ...

    def generate_pptx(self, output_path: str) -> str:
        tpl = TEMPLATES_DIR / self.template_file
        if not tpl.exists():
            raise FileNotFoundError(f"Template não encontrado: {tpl}")
        prs = Presentation(str(tpl))
        slide = prs.slides[0]
        self._fill_placeholders(slide, self.compute())
        charts = self._compute_charts()
        if charts:
            self._fill_chart_shapes(slide.shapes, charts)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def _compute_charts(self) -> dict:
        """Override para retornar dados de gráficos: { chart_name: { categories, series } }"""
        return {}

    def _fill_chart_shapes(self, shapes, charts: dict):
        """Atualiza dados de gráficos pelo nome da shape via XML cache."""
        for shape in shapes:
            if shape.shape_type == 6:  # GROUP
                self._fill_chart_shapes(shape.shapes, charts)
                continue
            if shape.name not in charts or not shape.has_chart:
                continue
            spec = charts[shape.name]
            self._update_chart_xml(
                shape.chart, spec["categories"], spec["series"]
            )
            if "number_format" in spec:
                self._apply_number_format(
                    shape.chart, spec["number_format"]
                )

    @staticmethod
    def _update_cache(cache, items, etree, ns):
        """Limpa e reescreve os <c:pt> de um strCache ou numCache."""
        for pt in cache.findall(f"{{{ns}}}pt"):
            cache.remove(pt)
        pt_count = cache.find(f"{{{ns}}}ptCount")
        if pt_count is not None:
            pt_count.set("val", str(len(items)))
        for i, item in enumerate(items):
            pt = etree.SubElement(cache, f"{{{ns}}}pt")
            pt.set("idx", str(i))
            v = etree.SubElement(pt, f"{{{ns}}}v")
            v.text = str(item)

    @staticmethod
    def _update_ref_formula(ref_el, n_items, ns):
        """Ajusta o range na fórmula do strRef/numRef (ex: Sheet1!$A$2:$A$8)."""
        if ref_el is None:
            return
        f_el = ref_el.find(f"{{{ns}}}f")
        if f_el is None or f_el.text is None:
            return
        m = re.match(r"^(.+!\$\w+\$)(\d+)(:\$\w+\$)(\d+)$", f_el.text)
        if m:
            start_row = int(m.group(2))
            new_end = start_row + n_items - 1
            f_el.text = f"{m.group(1)}{start_row}{m.group(3)}{new_end}"

    @staticmethod
    def _update_chart_xml(chart, categories, series_data):
        """
        Atualiza o cache XML do gráfico diretamente.
        Funciona com dados embarcados e links externos.
        """
        from lxml import etree
        ns = "http://schemas.openxmlformats.org/drawingml/2006/chart"

        chart_space = chart._chartSpace
        all_ser = chart_space.findall(f".//{{{ns}}}ser")

        for ser_idx, ser in enumerate(all_ser):
            if ser_idx >= len(series_data):
                break

            _, values = series_data[ser_idx]

            # ── Atualiza categorias (strCache OU numCache) ──────────────
            cat_el = ser.find(f".//{{{ns}}}cat")
            if cat_el is not None:
                for tag in ("strCache", "numCache"):
                    cache = cat_el.find(f".//{{{ns}}}{tag}")
                    if cache is not None:
                        SlideGenerator._update_cache(
                            cache, categories, etree, ns
                        )
                for tag in ("strRef", "numRef"):
                    ref = cat_el.find(f"{{{ns}}}{tag}")
                    if ref is not None:
                        SlideGenerator._update_ref_formula(
                            ref, len(categories), ns
                        )

            # ── Atualiza valores (numCache) ─────────────────────────────
            val_el = ser.find(f".//{{{ns}}}val")
            if val_el is not None:
                num_cache = val_el.find(f".//{{{ns}}}numCache")
                if num_cache is not None:
                    SlideGenerator._update_cache(
                        num_cache, values, etree, ns
                    )
                for tag in ("numRef",):
                    ref = val_el.find(f"{{{ns}}}{tag}")
                    if ref is not None:
                        SlideGenerator._update_ref_formula(
                            ref, len(values), ns
                        )

    @staticmethod
    def _apply_number_format(chart, fmt_code: str):
        """Força o formatCode em todos os numCache e dLbl de todas as séries."""
        from lxml import etree
        ns = "http://schemas.openxmlformats.org/drawingml/2006/chart"

        chart_space = chart._chartSpace

        for num_fmt in chart_space.findall(f".//{{{ns}}}numFmt"):
            parent_tag = num_fmt.getparent().tag.split("}")[-1] if "}" in num_fmt.getparent().tag else num_fmt.getparent().tag
            if parent_tag in ("numCache", "dLbls", "dLbl"):
                num_fmt.set("formatCode", fmt_code)
                num_fmt.set("sourceLinked", "0")

        for num_cache in chart_space.findall(f".//{{{ns}}}numCache"):
            parent = num_cache.getparent()
            parent_tag = parent.tag.split("}")[-1] if "}" in parent.tag else parent.tag
            if parent_tag in ("numRef",):
                gp = parent.getparent()
                gp_tag = gp.tag.split("}")[-1] if "}" in gp.tag else gp.tag
                if gp_tag == "val":
                    existing = num_cache.find(f"{{{ns}}}formatCode")
                    if existing is not None:
                        existing.text = fmt_code
                    else:
                        fc = etree.SubElement(num_cache, f"{{{ns}}}formatCode")
                        fc.text = fmt_code

    def _fill_placeholders(self, slide, valores: dict):
        """
        Preenche shapes pelo nome (shape.name == chave do dict).
        Preserva formatação original — substitui apenas o texto.
        Percorre recursivamente shapes dentro de grupos.
        """
        self._fill_shapes(slide.shapes, valores)

    def _fill_shapes(self, shapes, valores: dict):
        from copy import deepcopy
        from lxml import etree

        nsmap = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}

        for shape in shapes:
            if shape.shape_type == 6:  # GROUP
                self._fill_shapes(shape.shapes, valores)
                continue
            if shape.name not in valores or not shape.has_text_frame:
                continue
            val = str(valores[shape.name])
            tf = shape.text_frame
            for i, para in enumerate(tf.paragraphs):
                p = para._p
                if i == 0:
                    if para.runs:
                        para.runs[0].text = val
                        for run in para.runs[1:]:
                            run.text = ""
                    else:
                        fld = p.find("a:fld", nsmap)
                        if fld is not None:
                            rpr = fld.find("a:rPr", nsmap)
                            fld_idx = list(p).index(fld)
                            new_r = etree.Element(f"{{{nsmap['a']}}}r")
                            if rpr is not None:
                                new_r.insert(0, deepcopy(rpr))
                            t = etree.SubElement(new_r, f"{{{nsmap['a']}}}t")
                            t.text = val
                            p.insert(fld_idx, new_r)
                            p.remove(fld)
                        else:
                            run = para.add_run()
                            run.text = val
                else:
                    for run in para.runs:
                        run.text = ""
                    for fld in p.findall("a:fld", nsmap):
                        p.remove(fld)

    def export_excel(self, output_path: str) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame([self.compute()]).to_excel(output_path, index=False)
        return output_path

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nome": self.nome,
            "template_file": self.template_file,
            "tem_grafico": self.tem_grafico,
        }
