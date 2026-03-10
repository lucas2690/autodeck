"""
Utilitario para inspecionar shapes de um template .pptx.

Uso:
    python backend/utils/inspect_template.py templates/template_projetos_pdi.pptx

Exibe todos os shapes do slide (inclusive dentro de grupos),
seus nomes, tipos e texto atual.
"""

import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu


EXPECTED_KEYS = {
    "projetos_pdi": [
        "periodo_titulo", "projetos_contratados", "desc_execucao",
        "projetos_concluidos", "empresas_apoiadas", "pct_micro_pequenas",
        "pct_primeiro_contrato", "investimento_total", "desc_execucao_inv",
        "pct_embrapii", "pct_empresas", "pct_unidades", "alavancagem",
        "data_atualizacao",
    ],
}


def emu_to_cm(emu: int) -> float:
    return round(emu / 914400 * 2.54, 2)


def print_shapes(shapes, indent=0):
    prefix = "  " + "  " * indent
    found_names = []

    for shape in shapes:
        if shape.shape_type == 6:  # GROUP
            print(f"{prefix}[GRUPO] {shape.name}")
            found_names += print_shapes(shape.shapes, indent + 1)
            continue

        texto = ""
        if shape.has_text_frame:
            texto = shape.text_frame.text.replace("\n", " | ")
            if len(texto) > 60:
                texto = texto[:57] + "..."

        tipo = str(shape.shape_type).replace("MSO_SHAPE_TYPE.", "")
        marker = " <<" if shape.has_text_frame else ""
        print(f"{prefix}{shape.name:<35} {tipo:<15} {texto}{marker}")
        found_names.append(shape.name)

    return found_names


def inspect(pptx_path: str):
    prs = Presentation(pptx_path)
    print(f"\n{'=' * 75}")
    print(f"  Template: {pptx_path}")
    print(f"  Slides: {len(prs.slides)}")
    print(f"  Dimensoes: {emu_to_cm(prs.slide_width)} cm x {emu_to_cm(prs.slide_height)} cm")
    print(f"{'=' * 75}\n")

    for slide_idx, slide in enumerate(prs.slides):
        print(f"-- Slide {slide_idx + 1} {'- ' * 30}\n")
        print(f"  {'NOME DA SHAPE':<35} {'TIPO':<15} TEXTO   (<< = tem text_frame)")
        print(f"  {'-' * 35} {'-' * 15} {'-' * 40}")

        found = print_shapes(slide.shapes)

        # Comparar com chaves esperadas
        slide_stem = Path(pptx_path).stem.replace("template_", "")
        if slide_stem in EXPECTED_KEYS:
            expected = EXPECTED_KEYS[slide_stem]
            ok = [k for k in expected if k in found]
            missing = [k for k in expected if k not in found]

            print(f"\n  --- DIAGNOSTICO ---")
            print(f"  Chaves encontradas:  {len(ok)}/{len(expected)}")
            if ok:
                print(f"  OK: {', '.join(ok)}")
            if missing:
                print(f"  FALTANDO: {', '.join(missing)}")
            extra = [n for n in found if n not in expected and n not in ("",)]
            if extra:
                print(f"  Extras (nao usadas pelo Python): {', '.join(extra)}")

        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python inspect_template.py <caminho.pptx>")
        sys.exit(1)
    path = sys.argv[1]
    if not Path(path).exists():
        print(f"Arquivo nao encontrado: {path}")
        sys.exit(1)
    inspect(path)
