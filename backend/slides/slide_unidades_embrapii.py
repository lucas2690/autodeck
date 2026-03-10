import pandas as pd
from datetime import datetime
from .base import SlideGenerator


TIPO_PUBLICA = {
    "Universidade Federal",
    "Universidade Estadual",
    "Instituto Federal",
    "Instituto Público",
}


class SlideUnidadesEmbrapii(SlideGenerator):
    id = "unidades_embrapii"
    nome = "Unidades EMBRAPII"
    template_file = "template_unidades_embrapii.pptx"
    tem_grafico = True

    def _ue_ativas(self, filtered: dict) -> pd.DataFrame:
        """Retorna apenas unidades com status_credenciamento == 'Ativo'."""
        ue = filtered["ue"].copy()
        if "status_credenciamento" in ue.columns and len(ue):
            ue = ue[ue["status_credenciamento"].astype(str).str.strip().str.lower() == "ativo"]
        return ue

    @staticmethod
    def _classificar_publica_privada(tipo: str) -> str:
        if pd.isna(tipo):
            return "Privada"
        return "Pública" if tipo.strip() in TIPO_PUBLICA else "Privada"

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        ue = self._ue_ativas(filtered)

        n_unidades = len(ue)
        n_ufs = int(ue["uf"].nunique()) if "uf" in ue.columns and len(ue) else 0
        col_municipio = "cidade" if "cidade" in ue.columns else "municipio"
        n_municipios = (
            int(ue[col_municipio].nunique())
            if col_municipio in ue.columns and len(ue)
            else 0
        )

        return {
            "unidades_embrapii": str(n_unidades),
            "ufs": str(n_ufs),
            "municipios": str(n_municipios),
        }

    def _compute_charts(self) -> dict:
        filtered = self._filtered_data()
        ue = self._ue_ativas(filtered)

        col_data = "data_assinatura_plano_acao"
        if col_data not in ue.columns or ue[col_data].isna().all():
            anos = list(range(2014, datetime.now().year + 2))
            evolucao = [0] * len(anos)
        else:
            ue["_ano"] = pd.to_datetime(ue[col_data], errors="coerce").dt.year
            ue = ue.dropna(subset=["_ano"])
            ano_min = int(ue["_ano"].min()) if len(ue) else 2014
            ano_max = max(int(ue["_ano"].max()), datetime.now().year)
            anos = list(range(ano_min, ano_max + 1))
            evolucao = []
            for ano in anos:
                count = (ue["_ano"] <= ano).sum()
                evolucao.append(int(count))

        categorias_evolucao = [str(a) for a in anos]

        col_tipo = "tipo_instituicao"
        if col_tipo not in ue.columns:
            tipos_cats = ["Não informado"]
            tipos_vals = [len(ue)]
            tipos_pct = [1.0] if ue else [0.0]
        else:
            contagem = ue[col_tipo].value_counts()
            tipos_cats = contagem.index.tolist()
            tipos_vals = [int(v) for v in contagem.values]
            total_tipos = sum(tipos_vals)
            tipos_pct = [
                round(v / total_tipos, 4) if total_tipos else 0.0
                for v in tipos_vals
            ]

        if col_tipo in ue.columns and len(ue):
            ue = ue.copy()
            ue["_natureza"] = ue[col_tipo].map(self._classificar_publica_privada)
            pub_priv = ue["_natureza"].value_counts()
            publica = int(pub_priv.get("Pública", 0))
            privada = int(pub_priv.get("Privada", 0))
            total = publica + privada
            if total:
                pct_publica = round(publica / total, 3)
                pct_privada = round(privada / total, 3)
            else:
                pct_publica = pct_privada = 0.0
        else:
            pct_publica = 0.0
            pct_privada = 0.0

        return {
            "chart_evolucao_unidades": {
                "categories": categorias_evolucao,
                "series": [("Unidades Credenciadas", evolucao)],
            },
            "chart_unidades_por_tipo": {
                "categories": list(tipos_cats),
                "series": [("%", tipos_pct)],
            },
            "chart_unidades_por_tipo_valor": {
                "categories": list(tipos_cats),
                "series": [("Unidades", tipos_vals)],
            },
            "chart_publica_privada": {
                "categories": ["Pública", "Privada"],
                "series": [("%", [pct_publica, pct_privada])],
            },
        }
