"""
Preview engine — converte PPTX/PDF em PNG para previews rápidos.
"""

import os
import atexit
import base64
from pathlib import Path

from paths import PREVIEWS_DIR

_ppt_app = None
_com_initialized = False


def _ensure_com():
    global _com_initialized
    if not _com_initialized:
        import pythoncom
        pythoncom.CoInitialize()
        _com_initialized = True


def _get_ppt():
    """Retorna instância persistente do PowerPoint. Cria se necessário."""
    global _ppt_app
    _ensure_com()

    if _ppt_app is not None:
        try:
            _ = _ppt_app.Visible
            return _ppt_app
        except Exception:
            _ppt_app = None

    import win32com.client
    _ppt_app = win32com.client.DispatchEx("PowerPoint.Application")
    return _ppt_app


def _shutdown_ppt():
    global _ppt_app
    if _ppt_app is not None:
        try:
            _ppt_app.Quit()
        except Exception:
            pass
        _ppt_app = None


atexit.register(_shutdown_ppt)


def pptx_slide_to_base64(pptx_path: str, slide_index: int = 1,
                          width: int = 1280, height: int = 720) -> str:
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    pptx_abs = str(Path(pptx_path).resolve())
    png_path = str(PREVIEWS_DIR / (Path(pptx_path).stem + ".png"))

    ppt = _get_ppt()
    pres = ppt.Presentations.Open(pptx_abs, ReadOnly=True, WithWindow=False)
    try:
        pres.Slides(slide_index).Export(png_path, "PNG", width, height)
    finally:
        pres.Close()

    with open(png_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    return f"data:image/png;base64,{b64}"


def pdf_page_to_base64(pdf_path: str, page_index: int = 0, dpi: int = 150) -> str:
    """Converte uma página de PDF para base64 PNG usando PyMuPDF."""
    import fitz

    doc = fitz.open(pdf_path)
    try:
        page = doc[page_index]
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        png_data = pix.tobytes("png")
    finally:
        doc.close()

    b64 = base64.b64encode(png_data).decode("ascii")
    return f"data:image/png;base64,{b64}"
