# -*- coding: utf-8 -*-
"""精简版题库（保留全部选项，正确项标红加粗）：题干 + 选项行 + 紧凑排版。"""
import json, glob, os, sys
from docx import Document
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "exam-bank.docx"

def main():
    files = sorted(glob.glob(os.path.join(BASE, "data", "*.json")))
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Pt(36)
    sec.left_margin = sec.right_margin = Pt(48)

    st = doc.styles["Normal"]
    st.font.name = "等线"
    st.font.size = Pt(9.5)
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.line_spacing = 1.0

    t = doc.add_paragraph()
    tr = t.add_run("习近平新时代中国特色社会主义思想概论（2026）自测题题库（含选项·精简版）")
    tr.bold = True; tr.font.size = Pt(14)
    t.paragraph_format.space_after = Pt(4)

    total = 0
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        h = doc.add_paragraph()
        hr = h.add_run(f"{d['chapter']}（{len(d['questions'])}题）")
        hr.bold = True; hr.font.size = Pt(11)
        hr.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
        h.paragraph_format.space_before = Pt(6)
        h.paragraph_format.space_after = Pt(2)
        for q in d["questions"]:
            ans = q["correct"]
            p = doc.add_paragraph()
            r0 = p.add_run(f"{q['no']}.{'单选' if q['type']=='单选题' else ('多选' if q['type']=='多选题' else '判断')} ")
            r0.font.size = Pt(8); r0.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
            p.add_run(q["stem"].strip())
            p.paragraph_format.space_before = Pt(3)

            po = doc.add_paragraph()
            po.paragraph_format.left_indent = Pt(8)
            for k in sorted(q["options"]):
                txt = f"{k}. {q['options'][k]}　"
                r = po.add_run(txt)
                if k in ans:
                    r.bold = True; r.font.color.rgb = RGBColor(0xC0, 0x1C, 0x1C)
            r2 = po.add_run(f"【答案】{ans}")
            r2.bold = True; r2.font.color.rgb = RGBColor(0xC0, 0x1C, 0x1C)
            total += 1
    doc.save(OUT)
    print("OK", OUT, "exam=", len(files), "questions=", total)

if __name__ == "__main__":
    main()
