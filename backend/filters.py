import pandas as pd


def _is_active(filtros: dict, key: str) -> bool:
    v = filtros.get(key)
    return bool(v and v != "Todos")


def apply_filtros(data: dict, filtros: dict) -> dict:
    if not filtros:
        return data

    proj = data["projetos"]
    ue = data["ue"]
    emp = data["empresas"]
    eq = data["equipe"]

    if _is_active(filtros, "uf"):
        proj = proj[proj["ue_uf"] == filtros["uf"]]

    contract_years = pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
    if _is_active(filtros, "periodo_de"):
        proj = proj[contract_years >= int(filtros["periodo_de"])]
        contract_years = pd.to_datetime(proj["dt_contrato"], errors="coerce").dt.year
    if _is_active(filtros, "periodo_ate"):
        proj = proj[contract_years <= int(filtros["periodo_ate"])]

    if _is_active(filtros, "status"):
        proj = proj[proj["proj_status"] == filtros["status"]]

    if _is_active(filtros, "tipo_inst"):
        proj = proj[proj["ue_tipo_instituicao"] == filtros["tipo_inst"]]

    if _is_active(filtros, "modalidade"):
        proj = proj[proj["fin_modalidade_financiamento"] == filtros["modalidade"]]

    if _is_active(filtros, "parceria"):
        proj = proj[proj["fin_parceria"] == filtros["parceria"]]

    if _is_active(filtros, "tipo_projeto"):
        proj = proj[proj["cl_tipo_projeto"] == filtros["tipo_projeto"]]

    if _is_active(filtros, "area_aplicacao"):
        proj = proj[proj["cl_areaaplic_n1"] == filtros["area_aplicacao"]]

    if _is_active(filtros, "tech_hab"):
        proj = proj[proj["cl_techab_n1"] == filtros["tech_hab"]]

    if _is_active(filtros, "entregavel"):
        proj = proj[proj["cl_entregavel_n1"] == filtros["entregavel"]]

    if _is_active(filtros, "ue_nome"):
        proj = proj[proj["ue_nome"] == filtros["ue_nome"]]

    if _is_active(filtros, "parceiro") and "fin_parceiro" in proj.columns:
        proj = proj[proj["fin_parceiro"] == filtros["parceiro"]]

    if _is_active(filtros, "sebrae"):
        proj = proj[proj["fin_sebrae"] == filtros["sebrae"]]

    if _is_active(filtros, "contrato") and "fin_contrato" in proj.columns:
        proj = proj[proj["fin_contrato"] == filtros["contrato"]]

    if _is_active(filtros, "sebrae_contrato") and "fin_sebrae_contrato" in proj.columns:
        proj = proj[proj["fin_sebrae_contrato"] == filtros["sebrae_contrato"]]

    if _is_active(filtros, "bioeconomia"):
        proj = proj[proj["cl_bioeconomia_n1"] == filtros["bioeconomia"]]

    if _is_active(filtros, "nib") and "cl_nib_n1" in proj.columns:
        proj = proj[proj["cl_nib_n1"] == filtros["nib"]]

    if _is_active(filtros, "porte_empresa"):
        codigos = emp.loc[
            emp["empresa_porte"] == filtros["porte_empresa"], "cod_projeto"
        ].unique()
        proj = proj[proj["cod_projeto"].isin(codigos)]

    if _is_active(filtros, "empresa_regiao"):
        codigos = emp.loc[
            emp["empresa_regiao"] == filtros["empresa_regiao"], "cod_projeto"
        ].unique()
        proj = proj[proj["cod_projeto"].isin(codigos)]

    ue_codigos = proj["ue_codigo"].unique()
    cod_projetos = proj["cod_projeto"].unique()

    ue = ue[ue["co_unidade"].isin(ue_codigos)]
    emp = emp[emp["cod_projeto"].isin(cod_projetos)]
    eq = eq[eq["co_ue"].isin(ue_codigos)]

    return {"projetos": proj, "ue": ue, "empresas": emp, "equipe": eq}
