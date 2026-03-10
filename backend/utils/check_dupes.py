from pptx import Presentation
import sys

prs = Presentation(sys.argv[1])
target = sys.argv[2] if len(sys.argv) > 2 else None

def scan(shapes, path=""):
    for s in shapes:
        if s.shape_type == 6:
            scan(s.shapes, path + s.name + " > ")
            continue
        if target and s.name != target:
            continue
        txt = ""
        paras = 0
        if s.has_text_frame:
            paras = len(s.text_frame.paragraphs)
            txt = repr(s.text_frame.text[:80])
        print(f"  {path}{s.name}  |  paragraphs={paras}  |  text={txt}")

scan(prs.slides[0].shapes)
