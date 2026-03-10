"""Exportação de apresentações.

Mantém a função `generate_presentation` como API pública para
compatibilidade, delegando ao PptxRenderer.
"""

from loader import load_all
from renderers import PptxRenderer

_pptx = PptxRenderer()


def generate_presentation(slide_ids: list, filtros: dict, output_path: str) -> str:
    data = load_all()
    return _pptx.render(slide_ids, data, filtros, output_path)
