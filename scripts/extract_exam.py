# -*- coding: utf-8 -*-
"""切到整卷预览并抽取全部题目 -> raw json
用法: python extract_exam.py ch3
"""
import sys, time, json
from cdp import find, CDP

tag = sys.argv[1]
t = find("reVersionTestStartNew") or find("整卷预览")
c = CDP(t["webSocketDebuggerUrl"])
if "reVersionTestStartNew" in t.get("url", ""):
    c.eval("topreview()")
    time.sleep(3)
    t2 = find("整卷预览")
    c.close(); c = CDP(t2["webSocketDebuggerUrl"])
else:
    t2 = t
js = r"""
(() => {
 const out=[];
 document.querySelectorAll('.questionLi').forEach(q => {
   const t = q.querySelector('.colorShallow')?.innerText.replace(/\s+/g,' ').trim() || '';
   const m = t.match(/(单选题|多选题|判断题|填空题)\s*[，,]\s*([\d.]+)\s*分/);
   const stemEl = q.querySelector('.mark_name');
   let stem = stemEl ? stemEl.innerText.replace(/\s+/g,' ') : '';
   stem = stem.replace(/^\s*\d+\.\s*/, '').replace(/\s*标记\s*/, '').replace(/^\s*\([^)]*分\)\s*/, '').replace(/\s*（[\d.]+）\s*$/, '').trim();
   const opts = [...q.querySelectorAll('.answerBg')].map((o,i) => { let L=(o.querySelector('.num_option, .num_option_dx')?.innerText||'').trim(); if(!L) L='ABCDEFGH'[i]; return {letter:L, text:(o.querySelector('.answer_p')?.innerText||'').replace(/\s+/g,' ').trim()}; });
   out.push({qid:q.getAttribute('data'), type:m?m[1]:'', score:m?parseFloat(m[2]):null, stem, opts});
 });
 return JSON.stringify(out);
})()
"""
d = json.loads(c.eval(js))
json.dump(d, open(f"{tag}_raw.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("N =", len(d))
for i, q in enumerate(d, 1):
    print(f"{i}[{q['type']}{q['score']}] {q['stem']}")
    print("    " + " | ".join(f"{o['letter']}.{o['text']}" for o in q["opts"]))
c.close()
