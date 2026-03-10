import math
import pandas as pd
from datetime import datetime
from .base import SlideGenerator


class SlideProjetosPDI(SlideGenerator):
    id = "projetos_pdi"
    nome = "Projetos de PD&I Contratados"
    template_file = "template_projetos_pdi.pptx"
    tem_grafico = False

    @staticmethod
    def _fmt_valor(v: float) -> str:
        """Formata valor monetário pt-BR com escala adequada."""
        if abs(v) >= 1e9:
            return f"R$ {v / 1e9:,.2f} bilhões".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(v) >= 1e6:
            return f"R$ {v / 1e6:,.2f} milhões".replace(",", "X").replace(".", ",").replace("X", ".")
        if abs(v) >= 1e3:
            return f"R$ {v / 1e3:,.1f} mil".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def _round_pcts_to_100(values: list[float]) -> list[int]:
        """Arredonda percentuais garantindo que a soma seja exatamente 100."""
        if not values or sum(values) == 0:
            return [0] * len(values)
        floored = [math.floor(v) for v in values]
        remainders = [(values[i] - floored[i], i) for i in range(len(values))]
        diff = 100 - sum(floored)
        remainders.sort(key=lambda x: -x[0])
        for j in range(int(diff)):
            floored[remainders[j][1]] += 1
        return floored

    def _compute(self) -> dict:
        filtered = self._filtered_data()
        proj = filtered["projetos"]
        emp = filtered["empresas"]

        total = len(proj)

        mask_exec = proj["proj_status"].isin(["Em andamento", "Atrasado"])
        em_exec = int(mask_exec.sum())
        pct_exec = round(em_exec / total * 100) if total else 0

        concluidos = int(
            proj["proj_status"].isin(["Concluído", "Encerrado"]).sum()
        )

        n_empresas = int(emp["fk_cod_empresa"].nunique()) if len(emp) else 0

        emp_unicas = emp.drop_duplicates("fk_cod_empresa")
        porte = emp_unicas["empresa_porte"].value_counts()
        mp = porte.get("Microempresa", 0) + porte.get("Pequena", 0)
        pct_mp = round(mp / n_empresas * 100) if n_empresas else 0

        proj_por_emp = emp.groupby("fk_cod_empresa")["cod_projeto"].nunique()
        primeiro = int((proj_por_emp == 1).sum())
        pct_primeiro = round(primeiro / n_empresas * 100) if n_empresas else 0

        c_total = self._col("vlr_nominal_total")
        c_embrapii = self._col("vlr_nominal_embrapii")
        c_empresa = self._col("vlr_nominal_empresa")
        c_ue = self._col("vlr_nominal_ue")

        inv_total = float(proj[c_total].sum())
        inv_embrapii = float(proj[c_embrapii].sum())
        inv_empresa = float(proj[c_empresa].sum())
        inv_ue = float(proj[c_ue].sum())

        inv_exec = float(proj.loc[mask_exec, c_total].sum())
        pct_inv_exec = round(inv_exec / inv_total * 100, 1) if inv_total else 0

        inv_tripartite = inv_embrapii + inv_empresa + inv_ue
        if inv_tripartite:
            raw_pcts = [
                inv_embrapii / inv_tripartite * 100,
                inv_empresa / inv_tripartite * 100,
                inv_ue / inv_tripartite * 100,
            ]
            pct_emb, pct_emp_inv, pct_ue_inv = self._round_pcts_to_100(raw_pcts)
        else:
            pct_emb = pct_emp_inv = pct_ue_inv = 0

        alav = round(inv_total / inv_embrapii, 2) if inv_embrapii else 0

        datas = pd.to_datetime(proj["dt_contrato"], errors="coerce").dropna()
        ano_min = int(datas.dt.year.min()) if len(datas) else datetime.now().year
        ano_max = int(datas.dt.year.max()) if len(datas) else datetime.now().year

        fmt_n = self._fmt_n
        fmt_v = self._fmt_valor

        return {
            "periodo_titulo": f"{ano_min} A {ano_max}",

            "projetos_contratados": fmt_n(total),
            "desc_execucao": (
                f"{fmt_n(em_exec)} em execução ({pct_exec}% do total)"
            ),
            "projetos_concluidos": fmt_n(concluidos),

            "empresas_apoiadas": fmt_n(n_empresas),
            "pct_micro_pequenas": f"{pct_mp}%",
            "pct_primeiro_contrato": f"{pct_primeiro}%",

            "investimento_total": fmt_v(inv_total),
            "desc_execucao_inv": (
                f"{fmt_v(inv_exec)} em execução "
                f"({str(pct_inv_exec).replace('.', ',')}% do total)"
            ),
            "pct_embrapii": f"{pct_emb}%",
            "pct_empresas": f"{pct_emp_inv}%",
            "pct_unidades": f"{pct_ue_inv}%",
            "alavancagem": f"R$ {alav:.2f}".replace(".", ","),
        }
