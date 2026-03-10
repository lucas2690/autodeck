import pandas as pd

from paths import DATA_FILE

SHEETS = {
    "ue":        "ue_unidades_embrapii",
    "equipe":    "ue_equipe",
    "contratos": "ue_contratos_aditivos",
    "empresas":  "ue_projetos_empresas",
    "projetos":  "ue_portfolio_projetos",
}

_cache: dict[str, pd.DataFrame] | None = None


def load_all(force_reload: bool = False) -> dict[str, pd.DataFrame]:
    global _cache
    if _cache is None or force_reload:
        _cache = {
            key: pd.read_excel(DATA_FILE, sheet_name=sheet, engine="openpyxl")
            for key, sheet in SHEETS.items()
        }
    return _cache
