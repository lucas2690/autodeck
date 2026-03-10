from pptx import Presentation
from lxml import etree
import sys

prs = Presentation(sys.argv[1])
target = sys.argv[2]

def scan(shapes, path=""):
    for s in shapes:
        if s.shape_type == 6:
            scan(s.shapes, path + s.name + " > ")
            continue
        if s.name != target:
            continue
        print(f"Shape: {path}{s.name}")
        if s.has_text_frame:
            for i, para in enumerate(s.text_frame.paragraphs):
                runs = list(para.runs)
                print(f"  Paragrafo {i}: runs={len(runs)}, text={para.text!r}")
                for j, r in enumerate(runs):
                    print(f"    Run {j}: text={r.text!r}")
                # Show raw XML
                xml = etree.tostring(para._p, pretty_print=True).decode()
                print(f"  XML:\n{xml}")

scan(prs.slides[0].shapes)
