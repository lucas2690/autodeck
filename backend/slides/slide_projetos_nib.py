import pandas as pd
from datetime import datetime
from .base import SlideGenerator


NIB_COL = "cl_nib_n1"
NIB_ANO_INICIO = 2023

NIB_MISSOES = {
    1: "Cadeias agroindustriais sustentáveis e digitais para erradicar a fome",
    2: "Complexo da saúde resiliente para a prevenção e o tratamento de doenças",
    3: "Infraestrutura sustentável para a integração produtiva",
    4: "Transformação digital da indústria para ampliar a produtividade",
    5: "Descarbonização da indústria, viabilização da transição energética e bioeconomia",
    6: "Tecnologias críticas para a soberania e a defesa nacionais",
}

MISSAO_KEYWORDS = {
    1: ["agroindustr", "fome"],
    2: ["saúde", "saude", "doença", "doenca", "prevenção", "prevencao"],
    3: ["infraestrutura", "integração produtiva", "integracao produtiva"],
    4: ["transformação digital", "transformacao digital", "produtividade"],
    5: ["descarbonização", "descarbonizacao", "transição energética", "transicao energetica"],
    6: ["defesa", "soberania", "tecnologias críticas", "tecnologias criticas"],
}


class SlideProjetosNIB(SlideGenerator):
    id = "projetos_nib"
    nome = "Projetos Alinhados à Nova Indústria Brasil"
    template_file = "template_projetos_nib.pptx"
    tem_grafico = False

    @staticmethod
    def _fmt_pct(v: float) -> str:
        return f"{v:,.1f}%".replace(".", ",")

    @staticmethod
    def _fmt_valor_curto(v: float) -> str:
        if abs(v) >= 1e9:
            txt = f"{v / 1e9:,.2f} bi"
        elif abs(v) >= 1e6:
            txt = f"{v / 1e6:,.1f} mi"
        elif abs(v) >= 1e3:
            txt = f"{v / 1e3:,.1f} mil"
        else:
            txt = f"{v:,.0f}"
        return txt.replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def _fmt_valor_total(v: float) -> str:
        if abs(v) >= 1e9:
            txt = f"R${v / 1e9:,.2f} bi"
        elif abs(v) >= 1e6:
            txt = f"R${v / 1e6:,.1f} mi"
        else:
            txt = f"R${v:,.0f}"
        return txt.replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def _map_missao(val) -> int | None:
        if pd.isna(val):
            return None
        val_str = str(val).strip()
        if val_str.lower() in ("não se aplica", "nao se aplica", ""):
            return None

        val_lower = val_str.lower()
        for num, keywords in MISSAO_KEYWORDS.items():
            if any(kw in val_lower for kw in keywords):
                return num
        return None

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"].copy()

        c_total = self._col("vlr_nominal_total")

        if NIB_COL not in proj.columns:
            return self._empty_result()

        proj["_ano_contrato"] = (
            pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
        )

        ano_corte = NIB_ANO_INICIO
        periodo_de = self.filtros.get("periodo_de")
        if periodo_de and periodo_de != "Todos":
            ano_corte = max(ano_corte, int(periodo_de))

        mask = proj["_ano_contrato"] >= ano_corte

        periodo_ate = self.filtros.get("periodo_ate")
        if periodo_ate and periodo_ate != "Todos":
            mask = mask & (proj["_ano_contrato"] <= int(periodo_ate))

        proj_periodo = proj[mask].copy()

        total_portfolio = len(proj_periodo)
        valor_portfolio = float(proj_periodo[c_total].sum())

        proj_periodo["_nib_missao"] = proj_periodo[NIB_COL].apply(self._map_missao)
        proj_nib = proj_periodo[proj_periodo["_nib_missao"].notna()].copy()

        total_nib = len(proj_nib)
        valor_nib = float(proj_nib[c_total].sum())

        pct_portfolio = (
            round(total_nib / total_portfolio * 100, 1) if total_portfolio else 0
        )
        pct_valor = (
            round(valor_nib / valor_portfolio * 100, 1) if valor_portfolio else 0
        )

        datas = proj_nib["_ano_contrato"].dropna()
        ano_min = int(datas.min()) if len(datas) else ano_corte
        ano_max = int(datas.max()) if len(datas) else datetime.now().year

        result: dict[str, str] = {
            "periodo_titulo": f"{ano_min} a {ano_max}",
            "total_projetos_nib": self._fmt_n(total_nib),
            "pct_portfolio": self._fmt_pct(pct_portfolio),
            "valor_total_nib": self._fmt_valor_total(valor_nib),
            "pct_valor_total": self._fmt_pct(pct_valor),
        }

        for m in range(1, 7):
            proj_m = proj_nib[proj_nib["_nib_missao"] == m]
            n_proj = len(proj_m)
            valor_m = float(proj_m[c_total].sum())

            pct_proj = round(n_proj / total_nib * 100, 1) if total_nib else 0
            pct_val = round(valor_m / valor_nib * 100, 1) if valor_nib else 0

            result[f"m{m}_projetos"] = self._fmt_n(n_proj)
            result[f"m{m}_pct_projetos"] = self._fmt_pct(pct_proj)
            result[f"m{m}_valor"] = self._fmt_valor_curto(valor_m)
            result[f"m{m}_pct_valor"] = self._fmt_pct(pct_val)

        return result

    def _empty_result(self) -> dict:
        result: dict[str, str] = {
            "periodo_titulo": "",
            "total_projetos_nib": "0",
            "pct_portfolio": "0,0%",
            "valor_total_nib": "R$0",
            "pct_valor_total": "0,0%",
        }
        for m in range(1, 7):
            result[f"m{m}_projetos"] = "0"
            result[f"m{m}_pct_projetos"] = "0,0%"
            result[f"m{m}_valor"] = "0,0 mi"
            result[f"m{m}_pct_valor"] = "0,0%"
        return result
