from copy import deepcopy
from pptx import Presentation
from pptx.util import Inches
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.packuri import PackURI
from pathlib import Path
from lxml import etree
import tempfile
import os
import re
import zipfile
import shutil

from slides.registry import get_slide
from .base import Renderer

_SKIP_RELTYPES = {
    RT.SLIDE_LAYOUT,
    RT.NOTES_SLIDE,
    RT.NOTES_MASTER,
    RT.COMMENTS,
    RT.COMMENT_AUTHORS,
    RT.HANDOUT_MASTER,
}

_EXTRA_DEFAULTS = {
    "svg": "image/svg+xml",
}


def _rename_part_tree(part, counter, visited):
    if id(part) in visited:
        return
    visited.add(id(part))

    uri = str(part.partname)
    base, ext = os.path.splitext(uri)
    base_no_num = re.sub(r"\d+$", "", base)
    key = base_no_num + ext
    counter[key] = counter.get(key, 0) + 1
    part.partname = PackURI(f"{base_no_num}{counter[key]}{ext}")

    for rel in part.rels.values():
        if not rel.is_external:
            _rename_part_tree(rel.target_part, counter, visited)


def _copy_slide(src_slide, dst_prs, counter, visited):
    layout = dst_prs.slide_layouts[6]
    new_slide = dst_prs.slides.add_slide(layout)
    sp_tree = new_slide.shapes._spTree

    src_nsmap = src_slide._element.nsmap
    dst_nsmap = new_slide._element.nsmap
    missing = {k: v for k, v in src_nsmap.items() if k and k not in dst_nsmap}
    if missing:
        combined = {**dst_nsmap, **missing}
        new_root = etree.Element(new_slide._element.tag, nsmap=combined)
        new_root.attrib.update(new_slide._element.attrib)
        for child in list(new_slide._element):
            new_root.append(child)
        parent = new_slide._element.getparent()
        if parent is not None:
            idx = list(parent).index(new_slide._element)
            parent.remove(new_slide._element)
            parent.insert(idx, new_root)
        new_slide._element = new_root
        sp_tree = new_slide.shapes._spTree

    for child in list(sp_tree):
        tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag
        if tag not in ("nvGrpSpPr", "grpSpPr"):
            sp_tree.remove(child)

    for child in src_slide.shapes._spTree:
        tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag
        if tag not in ("nvGrpSpPr", "grpSpPr"):
            sp_tree.append(deepcopy(child))

    rid_map = {}
    for old_rid, rel in list(src_slide.part.rels.items()):
        if rel.reltype in _SKIP_RELTYPES or rel.is_external:
            continue
        _rename_part_tree(rel.target_part, counter, visited)
        new_rid = new_slide.part.relate_to(rel.target_part, rel.reltype)
        rid_map[old_rid] = new_rid

    if rid_map:
        for el in sp_tree.iter():
            for attr_name, attr_val in list(el.attrib.items()):
                if attr_val in rid_map:
                    el.set(attr_name, rid_map[attr_val])

    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    src_bg = src_slide._element.find(f"{{{ns_p}}}bg")
    if src_bg is not None:
        bg_copy = deepcopy(src_bg)
        if rid_map:
            for el in bg_copy.iter():
                for attr_name, attr_val in list(el.attrib.items()):
                    if attr_val in rid_map:
                        el.set(attr_name, rid_map[attr_val])
        new_slide._element.insert(0, bg_copy)

    return new_slide


def _fix_content_types(pptx_path: str):
    """Pós-processa o PPTX para adicionar Defaults faltantes em [Content_Types].xml."""
    ns = "http://schemas.openxmlformats.org/package/2006/content-types"
    tmp_path = pptx_path + ".tmp"

    with zipfile.ZipFile(pptx_path, "r") as zin:
        ct_xml = zin.read("[Content_Types].xml")
        ct_tree = etree.fromstring(ct_xml)

        existing_defaults = {
            el.get("Extension").lower()
            for el in ct_tree.findall(f"{{{ns}}}Default")
        }

        extensions_in_pkg = set()
        for name in zin.namelist():
            if name.startswith("["):
                continue
            ext = os.path.splitext(name)[1].lstrip(".").lower()
            if ext:
                extensions_in_pkg.add(ext)

        needs_fix = False
        for ext, ct in _EXTRA_DEFAULTS.items():
            if ext in extensions_in_pkg and ext not in existing_defaults:
                default_el = etree.SubElement(ct_tree, f"{{{ns}}}Default")
                default_el.set("Extension", ext)
                default_el.set("ContentType", ct)

                for override in list(ct_tree.findall(f"{{{ns}}}Override")):
                    pn = override.get("PartName", "")
                    if pn.lower().endswith(f".{ext}"):
                        ct_tree.remove(override)

                needs_fix = True

        if not needs_fix:
            return

        with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "[Content_Types].xml":
                    zout.writestr(
                        item,
                        etree.tostring(ct_tree, xml_declaration=True, encoding="UTF-8", standalone=True),
                    )
                else:
                    zout.writestr(item, zin.read(item.filename))

    shutil.move(tmp_path, pptx_path)


class PptxRenderer(Renderer):
    format_name = "pptx"
    file_extension = ".pptx"

    def render(self, slide_ids, data, filtros, output_path):
        merged = Presentation()
        merged.slide_width = Inches(13.33)
        merged.slide_height = Inches(7.5)

        counter = {}
        visited = set()

        with tempfile.TemporaryDirectory() as tmp:
            for i, sid in enumerate(slide_ids):
                gen = get_slide(sid, data, filtros)
                tmp_path = os.path.join(tmp, f"{i:02d}_{sid}.pptx")
                gen.generate_pptx(tmp_path)

                src = Presentation(tmp_path)
                for src_slide in src.slides:
                    _copy_slide(src_slide, merged, counter, visited)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        merged.save(output_path)

        _fix_content_types(output_path)

        return output_path
