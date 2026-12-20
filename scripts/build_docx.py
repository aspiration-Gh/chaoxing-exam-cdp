# -*- coding: utf-8 -*-
"""把 data/*.json 汇总成一份 Word 题库（详细版）。用法: python build_docx.py out.docx"""
import json, glob, os, sys
from docx import Document
from docx.shared import Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "exam-bank.docx"

def main():
    files = sorted(glob.glob(os.path.join(BASE, "data", "*.json")))
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "等线"
    st.font.size = Pt(10.5)
    doc.add_heading("习近平新时代中国特色社会主义思想概论（2026）自测题题库", level=0)
    doc.add_paragraph("来源：学习通「考试」列表 2026自测题（导论 + 第一~十一章）。每题含题干、全部选项、正确答案、我的作答与对错；错题附错因/知识点。")

    total_q = 0
    total_wrong = 0
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        qs = d["questions"]
        wrong = [q for q in qs if q["mine"] != q["correct"]]
        total_q += len(qs); total_wrong += len(wrong)
        doc.add_heading(f"{d['chapter']}（{len(qs)}题，错{len(wrong)}题）", level=1)
        p = doc.add_paragraph(d.get("score_note", ""))
        for r in p.runs: r.italic = True
        for q in qs:
            ok = q["mine"] == q["correct"]
            head = doc.add_paragraph()
            run = head.add_run(f"{q['no']}.（{q['type']}，{q['score']:g}分）{q['stem']}")
            run.bold = True
            for k in sorted(q["options"]):
                doc.add_paragraph(f"　{k}. {q['options'][k]}", style="List Paragraph")
            ans = doc.add_paragraph()
            r1 = ans.add_run(f"　【正确答案】{q['correct']}　【我的答案】{q['mine']}　")
            r2 = ans.add_run("✔ 正确" if ok else "✘ 错误")
            r1.bold = True
            r2.bold = True
            r2.font.color.rgb = RGBColor(0x1E, 0x7D, 0x32) if ok else RGBColor(0xC6, 0x28, 0x28)
            if q.get("note"):
                doc.add_paragraph(f"　【错因/知识点】{q['note']}")
    doc.save(OUT)
    print(f"OK {OUT} exam={len(files)} questions={total_q} wrong={total_wrong}")

if __name__ == "__main__":
    main()
