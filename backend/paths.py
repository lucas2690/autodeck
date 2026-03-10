"""
Resolução centralizada de caminhos para dev e produção (PyInstaller).

Em dev:         paths relativos ao projeto (../templates, ../dados.xlsm, etc.)
Em produção:    paths relativos ao diretório do executável PyInstaller.
"""

import sys
import os
from pathlib import Path


def _is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def get_base_dir() -> Path:
    if _is_frozen():
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


BASE_DIR = get_base_dir()
TEMPLATES_DIR = BASE_DIR / "templates"
DATA_FILE = BASE_DIR / "dados.xlsm"
OUTPUT_DIR = BASE_DIR / "output"
PREVIEWS_DIR = OUTPUT_DIR / "previews"
