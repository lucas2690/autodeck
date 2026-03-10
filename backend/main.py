import json
import sys
import io
import traceback

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8")

from loader import load_all
from refresher import refresh
from exporter import generate_presentation
from slides.registry import REGISTRY, get_slide
from preview import pptx_slide_to_base64, pdf_page_to_base64
from filters import apply_filtros
from renderers import PdfRenderer
from reports import generate_relatorio_ue, get_ue_list


def build_filter_options(data: dict) -> dict:
    proj = data["projetos"]
    emp = data["empresas"]

    def sorted_unique(series):
        vals = sorted(series.dropna().astype(str).unique().tolist())
        return ["Todos"] + vals

    years = (
        pd.to_datetime(proj["dt_contrato"], errors="coerce")
        .dt.year.dropna().astype(int).unique().tolist()
    )

    year_options = ["Todos"] + [str(y) for y in sorted(years)]

    opts = {
        "periodo_de": year_options,
        "periodo_ate": ["Todos"] + [str(y) for y in sorted(years, reverse=True)],
        "uf": sorted_unique(proj["ue_uf"]),
        "ue_nome": sorted_unique(proj["ue_nome"]),
        "sebrae": sorted_unique(proj["fin_sebrae"]),
        "tipo_inst": sorted_unique(proj["ue_tipo_instituicao"]),
        "status": sorted_unique(proj["proj_status"]),
        "modalidade": sorted_unique(proj["fin_modalidade_financiamento"]),
        "parceria": sorted_unique(proj["fin_parceria"]),
        "tipo_projeto": sorted_unique(proj["cl_tipo_projeto"]),
        "area_aplicacao": sorted_unique(proj["cl_areaaplic_n1"]),
        "tech_hab": sorted_unique(proj["cl_techab_n1"]),
        "porte_empresa": sorted_unique(emp["empresa_porte"]),
        "empresa_regiao": sorted_unique(emp["empresa_regiao"]),
        "entregavel": sorted_unique(proj["cl_entregavel_n1"]),
        "bioeconomia": sorted_unique(proj["cl_bioeconomia_n1"]),
    }

    if "cl_nib_n1" in proj.columns:
        opts["nib"] = sorted_unique(proj["cl_nib_n1"])

    if "fin_parceiro" in proj.columns:
        opts["parceiro"] = sorted_unique(proj["fin_parceiro"])
    if "fin_contrato" in proj.columns:
        opts["contrato"] = sorted_unique(proj["fin_contrato"])
    if "fin_sebrae_contrato" in proj.columns:
        opts["sebrae_contrato"] = sorted_unique(proj["fin_sebrae_contrato"])

    return opts


def build_summary(data: dict) -> dict:
    proj = data["projetos"]
    ue = data["ue"]
    emp = data["empresas"]
    eq = data["equipe"]

    n_proj = len(proj)
    ticket_nominal = float(proj["vlr_nominal_total"].sum() / n_proj) if n_proj else 0
    ticket_ipca = float(proj["vlr_ipca_total"].sum() / n_proj) if n_proj and "vlr_ipca_total" in proj.columns else 0

    sebrae_nominal = float(proj["vlr_nominal_sebrae"].sum()) if "vlr_nominal_sebrae" in proj.columns else 0
    sebrae_ipca = float(proj["vlr_ipca_sebrae"].sum()) if "vlr_ipca_sebrae" in proj.columns else 0

    estudantes = int(proj["qtd_estudante"].sum()) if "qtd_estudante" in proj.columns else 0

    return {
        "total_ues": int(len(ue)),
        "ues_ativas": int((ue["status_credenciamento"] == "Ativo").sum()),

        "total_projetos": n_proj,
        "projetos_andamento": int((proj["proj_status"] == "Em andamento").sum()),
        "projetos_concluidos": int((proj["proj_status"] == "Concluído").sum()),
        "projetos_encerrados": int((proj["proj_status"] == "Encerrado").sum()),
        "projetos_cancelados": int((proj["proj_status"] == "Cancelado").sum()),
        "projetos_atrasados": int((proj["proj_status"] == "Atrasado").sum()),

        "total_empresas": int(emp["fk_cod_empresa"].nunique()) if len(emp) else 0,
        "total_equipe": int(eq["co_pessoa"].nunique()) if len(eq) else 0,
        "total_estudantes": estudantes,

        "nominal_total": float(proj["vlr_nominal_total"].sum()),
        "nominal_embrapii": float(proj["vlr_nominal_embrapii"].sum()),
        "nominal_empresa": float(proj["vlr_nominal_empresa"].sum()),
        "nominal_ue": float(proj["vlr_nominal_ue"].sum()),
        "nominal_sebrae": sebrae_nominal,
        "nominal_ticket": ticket_nominal,

        "ipca_total": float(proj["vlr_ipca_total"].sum()) if "vlr_ipca_total" in proj.columns else 0,
        "ipca_embrapii": float(proj["vlr_ipca_embrapii"].sum()) if "vlr_ipca_embrapii" in proj.columns else 0,
        "ipca_empresa": float(proj["vlr_ipca_empresa"].sum()) if "vlr_ipca_empresa" in proj.columns else 0,
        "ipca_ue": float(proj["vlr_ipca_ue"].sum()) if "vlr_ipca_ue" in proj.columns else 0,
        "ipca_sebrae": sebrae_ipca,
        "ipca_ticket": ticket_ipca,
    }


def handle(cmd: dict) -> dict:
    action = cmd.get("action")

    if action == "ping":
        return {"status": "ok"}

    elif action == "refresh":
        refresh()
        load_all(force_reload=True)
        return {"status": "ok"}

    elif action == "get_filter_options":
        data = load_all()
        return build_filter_options(data)

    elif action == "get_summary":
        data = load_all()
        filtros = cmd.get("filtros", {})
        filtered = apply_filtros(data, filtros)
        return build_summary(filtered)

    elif action == "list_slides":
        return {"slides": list(REGISTRY.keys())}

    elif action == "generate_pptx":
        path = generate_presentation(
            slide_ids=cmd["slides"],
            filtros=cmd["filtros"],
            output_path=cmd["output_path"],
        )
        return {"path": path}

    elif action == "generate_pdf":
        data = load_all()
        renderer = PdfRenderer()
        path = renderer.render(
            slide_ids=cmd["slides"],
            data=data,
            filtros=cmd["filtros"],
            output_path=cmd["output_path"],
        )
        return {"path": path}

    elif action == "export_slide_excel":
        data = load_all()
        gen = get_slide(cmd["slide_id"], data, cmd["filtros"])
        path = gen.export_excel(cmd["output_path"])
        return {"path": path}

    elif action == "preview_slide":
        import tempfile, os
        data = load_all()
        filtros = cmd.get("filtros", {})
        gen = get_slide(cmd["slide_id"], data, filtros)
        tmp_dir = os.path.join(tempfile.gettempdir(), "autodeck_previews")
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_pptx = os.path.join(tmp_dir, f"{cmd['slide_id']}.pptx")
        gen.generate_pptx(tmp_pptx)
        image = pptx_slide_to_base64(tmp_pptx)
        return {"image": image}

    elif action == "get_ue_list":
        return {"ue_list": get_ue_list()}

    elif action == "preview_relatorio_ue":
        import tempfile, os
        ue_codigo = cmd["ue_codigo"]
        filtros = cmd.get("filtros", {})
        tmp_dir = os.path.join(tempfile.gettempdir(), "autodeck_previews")
        os.makedirs(tmp_dir, exist_ok=True)
        safe = ue_codigo.replace("/", "_").replace("\\", "_")
        tmp_pdf = os.path.join(tmp_dir, f"preview_ue_{safe}.pdf")
        generate_relatorio_ue(ue_codigo, filtros, tmp_pdf)
        image = pdf_page_to_base64(tmp_pdf)
        return {"image": image}

    elif action == "generate_relatorio_ue":
        path = generate_relatorio_ue(
            ue_codigo=cmd["ue_codigo"],
            filtros=cmd.get("filtros", {}),
            output_path=cmd["output_path"],
        )
        return {"path": path}

    return {"error": f"Ação desconhecida: {action}"}


if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        _id = None
        try:
            cmd = json.loads(line)
            _id = cmd.pop("_id", None)
            result = handle(cmd)
        except Exception as e:
            detail = traceback.format_exc()
            print(detail, file=sys.stderr, flush=True)
            result = {"error": str(e), "detail": detail}
        if _id is not None:
            result["_id"] = _id
        print(json.dumps(result, ensure_ascii=False), flush=True)
