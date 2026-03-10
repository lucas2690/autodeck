"""Renderer PDF — gera PPTX via PptxRenderer e converte para PDF via PowerPoint COM."""

import os
import tempfile
from pathlib import Path

from .base import Renderer
from .pptx_renderer import PptxRenderer

PP_SAVE_AS_PDF = 32


def _pptx_to_pdf(pptx_path: str, pdf_path: str) -> str:
    """Converte PPTX para PDF usando PowerPoint COM (Windows)."""
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    try:
        ppt = win32com.client.DispatchEx("PowerPoint.Application")
        pptx_abs = str(Path(pptx_path).resolve())
        pdf_abs = str(Path(pdf_path).resolve())

        pres = ppt.Presentations.Open(pptx_abs, ReadOnly=True, WithWindow=False)
        try:
            pres.SaveAs(pdf_abs, PP_SAVE_AS_PDF)
        finally:
            pres.Close()
        ppt.Quit()
    finally:
        pythoncom.CoUninitialize()

    return pdf_abs


class PdfRenderer(Renderer):
    format_name = "pdf"
    file_extension = ".pdf"

    def __init__(self):
        self._pptx_renderer = PptxRenderer()

    def render(self, slide_ids, data, filtros, output_path):
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_pptx = os.path.join(tmp, "presentation.pptx")
            self._pptx_renderer.render(slide_ids, data, filtros, tmp_pptx)
            _pptx_to_pdf(tmp_pptx, output_path)

        return output_path
