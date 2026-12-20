# -*- coding: utf-8 -*-
"""把查看详情抓下来的 review json 转成 data/*.json（含正确答案校正）"""
import json, re, sys

def conv(src, dst, chapter, title, fixes=None, notes=None):
    fixes = fixes or {}
    notes = notes or {}
    rows = json.load(open(src, encoding="utf-8"))
    out = []
    wrong = []
    for q in rows:
        no = q["no"]
        opts = {}
        for line in q["opts"]:
            m = re.match(r"^([A-H])\.\s?(.*)$", line)
            if m:
                opts[m.group(1)] = m.group(2).strip()
        stem = re.sub(r"\s+", " ", q["stem"]).strip()
        mine = re.sub(r"[^A-H\u5bf9\u9519]", "", q["mine"] or "")
        correct = fixes.get(str(no), mine)
        if not q["right"]:
            wrong.append(no)
        out.append({
            "no": no, "type": q["type"], "score": q["score"], "stem": stem,
            "options": opts, "correct": correct, "mine": mine,
            "note": notes.get(str(no), ""),
        })
    data = {"chapter": chapter, "title": title,
            "score_note": "%d题，满分100；答错%d题（%s）" % (len(out), len(wrong), "、".join("第%d题" % w for w in wrong) or "无"),
            "questions": out}
    json.dump(data, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", dst, "wrong:", wrong)

if __name__ == "__main__":
    conv("ch2_review.json", "data/03-dierzhang.json", "第二章", "2026自测题|第二章",
         fixes={"18": "AB", "20": "ABCD"},
         notes={"18": "原答ABC被判错。原文：\"中国式现代化，是中国共产党领导的社会主义现代化。\"这是对中国式现代化定性的话，是管总、管根本的。（《求是》2023年第10期）",
                "20": "原答ABC被判错。原文：必须坚持以经济建设为中心，坚持四项基本原则，坚持改革开放，坚持独立自主、自力更生，坚持道不变、志不改……（四项全选）"})
