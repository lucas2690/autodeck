"""Relatório por Unidade Embrapii — Ficha em PDF retrato (A4).

Gera um documento de uma página com todos os dados disponíveis da unidade,
formatado em retrato (formato folha).
"""

import os
from pathlib import Path
from datetime import datetime

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from loader import load_all
from filters import apply_filtros
from paths import BASE_DIR

LOGO_PATH = BASE_DIR / "frontend" / "public" / "embrapii-simple.png"

# ─── Paleta ───────────────────────────────────────────────
ACCENT      = HexColor("#003A70")
ACCENT_SOFT = HexColor("#E8EFF5")
TEXT_DARK   = HexColor("#111827")
TEXT_MID    = HexColor("#374151")
TEXT_MUTED  = HexColor("#6B7280")
BORDER      = HexColor("#E5E7EB")
GREEN       = HexColor("#10B981")
YELLOW      = HexColor("#F59E0B")
RED         = HexColor("#EF4444")
RED_DARK    = HexColor("#DC2626")
BG_CARD     = HexColor("#F9FAFB")

W, H = A4
MX   = 22 * mm
CW   = W - 2 * MX
ROW_H = 6.5 * mm


# ─── Formatação ──────────────────────────────────────────

def _brl(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "—"
    if abs(v) >= 1e9:
        s = f"{v / 1e9:,.2f} bi"
    elif abs(v) >= 1e6:
        s = f"{v / 1e6:,.1f} mi"
    elif abs(v) >= 1e3:
        s = f"{v / 1e3:,.0f} mil"
    else:
        s = f"{v:,.0f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def _num(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "—"
    return f"{int(v):,}".replace(",", ".")


def _get(row, *cols, fallback="—"):
    for c in cols:
        try:
            val = row[c]
            if pd.notna(val) and str(val).strip():
                return str(val).strip()
        except (KeyError, TypeError):
            pass
    return fallback


# ─── Coleta de dados ─────────────────────────────────────

def _col_sum(df, col):
    return float(df[col].sum()) if col in df.columns else 0.0


def _collect(ue_codigo: str, filtros: dict):
    data = load_all()
    ue_df = data["ue"]
    ue_rec = ue_df[ue_df["co_unidade"].astype(str) == str(ue_codigo)]
    proj_all = data["projetos"]
    proj_ue = proj_all[proj_all["ue_codigo"].astype(str) == str(ue_codigo)]

    ue_filtros = {**filtros, "ue_nome": "Todos"}
    filt = apply_filtros({**data, "projetos": proj_ue}, ue_filtros)
    pf, ef, qf = filt["projetos"], filt["empresas"], filt["equipe"]

    info = {}
    if len(ue_rec):
        r = ue_rec.iloc[0]
        info["nome"] = _get(r, "nome_unidade", "no_unidade")
        if info["nome"] == "—" and len(pf):
            info["nome"] = _get(pf.iloc[0], "ue_nome")
        info["tipo"] = _get(r, "tipo_instituicao", "ue_tipo_instituicao")
        info["uf"] = _get(r, "uf", "sigla_uf", "ue_uf")
        info["cidade"] = _get(r, "municipio", "cidade", "no_municipio")
        info["status"] = _get(r, "status_credenciamento")
        raw_dt = None
        for c in ("data_assinatura_plano_acao", "dt_credenciamento"):
            try:
                raw_dt = r[c]
                break
            except KeyError:
                pass
        if raw_dt is not None and pd.notna(raw_dt):
            try:
                info["dt_cred"] = pd.to_datetime(raw_dt).strftime("%d/%m/%Y")
            except Exception:
                info["dt_cred"] = str(raw_dt)
        else:
            info["dt_cred"] = "—"
    else:
        r0 = pf.iloc[0] if len(pf) else None
        info["nome"] = _get(r0, "ue_nome") if r0 is not None else ue_codigo
        info["tipo"] = _get(r0, "ue_tipo_instituicao") if r0 is not None else "—"
        info["uf"] = _get(r0, "ue_uf") if r0 is not None else "—"
        info["cidade"] = "—"
        info["status"] = "—"
        info["dt_cred"] = "—"

    info["codigo"] = ue_codigo

    n = len(pf)
    stats = {
        "n_proj": n,
        "andamento":  int((pf["proj_status"] == "Em andamento").sum()) if n else 0,
        "concluidos": int((pf["proj_status"] == "Concluído").sum()) if n else 0,
        "encerrados": int((pf["proj_status"] == "Encerrado").sum()) if n else 0,
        "cancelados": int((pf["proj_status"] == "Cancelado").sum()) if n else 0,
        "atrasados":  int((pf["proj_status"] == "Atrasado").sum()) if n else 0,

        "nom_total":    _col_sum(pf, "vlr_nominal_total"),
        "nom_embrapii": _col_sum(pf, "vlr_nominal_embrapii"),
        "nom_empresa":  _col_sum(pf, "vlr_nominal_empresa"),
        "nom_ue":       _col_sum(pf, "vlr_nominal_ue"),
        "nom_sebrae":   _col_sum(pf, "vlr_nominal_sebrae"),
        "nom_ticket":   _col_sum(pf, "vlr_nominal_total") / n if n else 0,

        "ipca_total":    _col_sum(pf, "vlr_ipca_total"),
        "ipca_embrapii": _col_sum(pf, "vlr_ipca_embrapii"),
        "ipca_empresa":  _col_sum(pf, "vlr_ipca_empresa"),
        "ipca_ue":       _col_sum(pf, "vlr_ipca_ue"),
        "ipca_sebrae":   _col_sum(pf, "vlr_ipca_sebrae"),
        "ipca_ticket":   _col_sum(pf, "vlr_ipca_total") / n if n else 0,

        "empresas":    int(ef["fk_cod_empresa"].nunique()) if len(ef) else 0,
        "equipe":      int(qf["co_pessoa"].nunique()) if len(qf) else 0,
        "estudantes":  int(pf["qtd_estudante"].sum()) if "qtd_estudante" in pf.columns else 0,
    }

    return info, stats


# ─── Helpers de desenho ──────────────────────────────────

def _header_bar(cv, y):
    h = 14 * mm
    y -= h
    cv.setFillColor(ACCENT)
    cv.rect(0, y, W, h, fill=1, stroke=0)

    center_y = y + h / 2
    text_x = MX

    if LOGO_PATH.exists():
        try:
            img = ImageReader(str(LOGO_PATH))
            iw, ih = img.getSize()
            logo_h = 5 * mm
            logo_w = logo_h * (iw / ih)
            cv.drawImage(
                img, MX, center_y - logo_h / 2,
                logo_w, logo_h, mask="auto",
            )
            text_x = MX + logo_w + 3 * mm
        except Exception:
            pass

    cv.setFillColor(white)
    cv.setFont("Helvetica-Bold", 10)
    text_h = 10 * 0.35
    cv.drawString(text_x, center_y - text_h, "FICHA DA UNIDADE EMBRAPII")

    cv.setFont("Helvetica", 7)
    cv.drawRightString(W - MX, center_y - 1 * mm, datetime.now().strftime("%d/%m/%Y"))
    return y


def _ue_header(cv, y, info):
    y -= 10 * mm
    cv.setFillColor(TEXT_DARK)
    cv.setFont("Helvetica-Bold", 16)
    nome = info["nome"]
    while cv.stringWidth(nome, "Helvetica-Bold", 16) > CW and len(nome) > 20:
        nome = nome[:-4] + "…"
    cv.drawString(MX, y, nome)

    y -= 5.5 * mm
    cv.setFont("Helvetica", 9)
    cv.setFillColor(TEXT_MUTED)
    cv.drawString(MX, y, info["tipo"])

    y -= 9 * mm
    chips = []
    if info["uf"] != "—":
        chips.append(("UF", info["uf"]))
    if info["cidade"] != "—":
        chips.append(("Cidade", info["cidade"]))
    if info["status"] != "—":
        chips.append(("Status", info["status"]))
    if info["dt_cred"] != "—":
        chips.append(("Credenciamento", info["dt_cred"]))

    x = MX
    for label, value in chips:
        txt = f"{label}: {value}"
        tw = cv.stringWidth(txt, "Helvetica", 7.5) + 10
        if x + tw > W - MX:
            x = MX
            y -= 6 * mm
        cv.setFillColor(ACCENT_SOFT)
        cv.roundRect(x, y - 1, tw, 14, 3, fill=1, stroke=0)
        cv.setFillColor(TEXT_MID)
        cv.setFont("Helvetica", 7.5)
        cv.drawString(x + 5, y + 2.5, txt)
        x += tw + 4

    return y


def _separator(cv, y, before=5, after=4):
    y -= before * mm
    cv.setStrokeColor(BORDER)
    cv.setLineWidth(0.5)
    cv.line(MX, y, W - MX, y)
    return y - after * mm


def _highlight_cards(cv, y, stats):
    cards = [
        (_num(stats["n_proj"]),     "Projetos"),
        (_brl(stats["nom_total"]),  "Investimento"),
        (_num(stats["empresas"]),   "Empresas"),
        (_num(stats["equipe"]),     "Pesquisadores"),
    ]
    gap = 3.5 * mm
    cw = (CW - 3 * gap) / 4
    ch = 17 * mm
    y -= ch

    for i, (val, lbl) in enumerate(cards):
        x = MX + i * (cw + gap)
        cv.setFillColor(BG_CARD)
        cv.setStrokeColor(BORDER)
        cv.setLineWidth(0.4)
        cv.roundRect(x, y, cw, ch, 4, fill=1, stroke=1)

        cv.setFillColor(ACCENT)
        cv.setFont("Helvetica-Bold", 12)
        vw = cv.stringWidth(val, "Helvetica-Bold", 12)
        cv.drawString(x + (cw - vw) / 2, y + ch - 9 * mm, val)

        cv.setFillColor(TEXT_MUTED)
        cv.setFont("Helvetica", 6.5)
        lw = cv.stringWidth(lbl, "Helvetica", 6.5)
        cv.drawString(x + (cw - lw) / 2, y + 3 * mm, lbl)

    return y


def _section_title(cv, y, title):
    y -= 7 * mm
    cv.setFillColor(TEXT_DARK)
    cv.setFont("Helvetica-Bold", 8.5)
    cv.drawString(MX, y, title.upper())
    return y - 3 * mm


def _card_box(cv, y, height):
    cv.setFillColor(white)
    cv.setStrokeColor(BORDER)
    cv.setLineWidth(0.4)
    cv.roundRect(MX, y - height, CW, height, 4, fill=1, stroke=1)


def _row(cv, y, label, val, bold=False, dot=None, last=False, val2=None):
    y -= ROW_H
    text_x = MX + 8

    if dot:
        cv.setFillColor(dot)
        cv.circle(text_x + 2, y + ROW_H / 2, 1.8, fill=1, stroke=0)
        text_x += 9

    cv.setFillColor(TEXT_DARK if bold else TEXT_MUTED)
    cv.setFont("Helvetica-Bold" if bold else "Helvetica", 8.5 if bold else 8)
    cv.drawString(text_x, y + 2 * mm, label)

    if val2 is not None:
        mid = MX + CW * 0.62
        cv.setFillColor(ACCENT if bold else TEXT_DARK)
        cv.setFont("Helvetica-Bold" if bold else "Helvetica", 8.5 if bold else 8)
        cv.drawRightString(mid, y + 2 * mm, val)
        cv.setFillColor(TEXT_MUTED)
        cv.setFont("Helvetica", 7.5)
        cv.drawRightString(MX + CW - 8, y + 2 * mm, val2)
    else:
        cv.setFillColor(ACCENT if bold else TEXT_DARK)
        cv.setFont("Helvetica-Bold" if bold else "Helvetica", 8.5 if bold else 8)
        cv.drawRightString(MX + CW - 8, y + 2 * mm, val)

    if not last:
        cv.setStrokeColor(BORDER)
        cv.setLineWidth(0.25)
        cv.line(MX + 6, y, MX + CW - 6, y)

    return y


# ─── Seções de conteúdo ──────────────────────────────────

def _draw_portfolio(cv, y, s):
    y = _section_title(cv, y, "Portfólio de Projetos")

    rows = [("Total de Projetos", _num(s["n_proj"]), True, None)]
    for lbl, key, clr in [
        ("Em Andamento", "andamento",  YELLOW),
        ("Concluídos",   "concluidos", GREEN),
        ("Encerrados",   "encerrados", TEXT_MUTED),
        ("Cancelados",   "cancelados", RED),
        ("Atrasados",    "atrasados",  RED_DARK),
    ]:
        if s[key]:
            rows.append((lbl, _num(s[key]), False, clr))

    h = len(rows) * ROW_H + 1.5 * mm
    _card_box(cv, y, h)
    for i, (lbl, val, bld, dot) in enumerate(rows):
        y = _row(cv, y, lbl, val, bold=bld, dot=dot, last=(i == len(rows) - 1))
    return y - 1.5 * mm


def _draw_investimento(cv, y, s):
    y = _section_title(cv, y, "Investimento")

    has_sebrae = s["nom_sebrae"] > 0 or s["ipca_sebrae"] > 0
    rows = [
        ("Investimento Total", "nom_total",    "ipca_total",    True,  None),
        ("EMBRAPII",           "nom_embrapii", "ipca_embrapii", False, ACCENT),
        ("Empresas",           "nom_empresa",  "ipca_empresa",  False, GREEN),
        ("Unidade EMBRAPII",   "nom_ue",       "ipca_ue",       False, TEXT_MUTED),
    ]
    if has_sebrae:
        rows.append(("Sebrae", "nom_sebrae", "ipca_sebrae", False, YELLOW))
    rows.append(("Ticket Médio / Projeto", "nom_ticket", "ipca_ticket", False, None))

    n_rows = len(rows) + 1
    h = n_rows * ROW_H + 1.5 * mm
    _card_box(cv, y, h)

    y -= ROW_H
    cv.setFillColor(TEXT_MUTED)
    cv.setFont("Helvetica", 6.5)
    mid = MX + CW * 0.62
    cv.drawRightString(mid, y + 2 * mm, "Nominal")
    cv.drawRightString(MX + CW - 8, y + 2 * mm, "Corrigido (IPCA)")
    cv.setStrokeColor(BORDER)
    cv.setLineWidth(0.25)
    cv.line(MX + 6, y, MX + CW - 6, y)

    for i, (lbl, k_nom, k_ipca, bld, dot) in enumerate(rows):
        last = i == len(rows) - 1
        y = _row(cv, y, lbl, _brl(s[k_nom]), bold=bld, dot=dot, last=last, val2=_brl(s[k_ipca]))

    return y - 1.5 * mm


def _draw_ecossistema(cv, y, s):
    y = _section_title(cv, y, "Ecossistema")

    rows = [
        ("Empresas Parceiras",    _num(s["empresas"])),
        ("Pesquisadores",         _num(s["equipe"])),
    ]
    if s["estudantes"]:
        rows.append(("Estudantes Envolvidos", _num(s["estudantes"])))

    h = len(rows) * ROW_H + 1.5 * mm
    _card_box(cv, y, h)
    for i, (lbl, val) in enumerate(rows):
        y = _row(cv, y, lbl, val, last=(i == len(rows) - 1))
    return y - 1.5 * mm


def _footer(cv):
    y = 10 * mm
    cv.setStrokeColor(BORDER)
    cv.setLineWidth(0.4)
    cv.line(MX, y + 4 * mm, W - MX, y + 4 * mm)
    cv.setFillColor(TEXT_MUTED)
    cv.setFont("Helvetica", 6.5)
    cv.drawString(MX, y, f"Gerado por AutoDeck \u00b7 EMBRAPII \u00b7 {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    cv.drawRightString(W - MX, y, "embrapii.org.br")


# ─── API pública ─────────────────────────────────────────

def generate_relatorio_ue(ue_codigo: str, filtros: dict, output_path: str, **_) -> str:
    """Gera PDF retrato (A4) com ficha completa da Unidade Embrapii."""
    info, stats = _collect(ue_codigo, filtros)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv = canvas.Canvas(output_path, pagesize=A4)
    cv.setTitle(f"Ficha UE \u2014 {info['nome']}")
    cv.setAuthor("AutoDeck \u00b7 EMBRAPII")

    y = H
    y = _header_bar(cv, y)
    y = _ue_header(cv, y, info)
    y = _separator(cv, y, before=6, after=4)
    y = _highlight_cards(cv, y, stats)
    y -= 3 * mm
    y = _draw_portfolio(cv, y, stats)
    y -= 2 * mm
    y = _draw_investimento(cv, y, stats)
    y -= 2 * mm
    y = _draw_ecossistema(cv, y, stats)
    _footer(cv)

    cv.save()
    return output_path


def get_ue_list() -> list[dict]:
    """Retorna lista de UEs disponíveis com código e nome."""
    data = load_all()
    proj = data["projetos"]
    pairs = (
        proj[["ue_codigo", "ue_nome"]]
        .drop_duplicates()
        .dropna(subset=["ue_codigo", "ue_nome"])
        .sort_values("ue_nome")
    )
    return [
        {"codigo": str(r["ue_codigo"]), "nome": str(r["ue_nome"])}
        for _, r in pairs.iterrows()
    ]
