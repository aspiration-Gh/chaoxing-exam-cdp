# -*- coding: utf-8 -*-
"""交卷 + 打开查看详情 + 抽 review json
用法: python submit_exam.py ch3
"""
import sys, time, json
from cdp import find, CDP, targets, http

tag = sys.argv[1]

def wait_for(pred, sec=30):
    for _ in range(sec*2):
        time.sleep(0.5)
        try:
            t = pred()
            if t: return t
        except Exception:
            pass
    return None

t = find("reVersionTestStartNew")
c = CDP(t["webSocketDebuggerUrl"])
c.eval("topreview()")
time.sleep(3); c.close()

t = find("整卷预览")
c = CDP(t["webSocketDebuggerUrl"])
c.eval("finalSubmit()")
time.sleep(2)
c.eval("finalSubmit(1)")
time.sleep(4)
url = c.eval("location.href")
print("after submit:", url[:120])

href = c.eval("(() => {const a=[...document.querySelectorAll('a')].find(a=>/查看试卷详情/.test(a.innerText)); return a?a.href:'';})()")
if not href:
    print("NO 查看详情 LINK"); sys.exit(1)
c.eval("location.href=%s" % json.dumps(href))
t = wait_for(lambda: find("查看详情"), 30)
c.close()
c = CDP(t["webSocketDebuggerUrl"])
time.sleep(2)
js = r"""
(()=>{
 const qs=[...document.querySelectorAll('.questionLi')].map(q=>{
   const lines=q.innerText.split('\n').map(s=>s.trim()).filter(Boolean);
   const head=lines.find(l=>/^\d+\.\s*\(/.test(l))||'';
   const m=head.match(/^(\d+)\.\s*\((单选题|多选题|判断题|填空题)[，,]\s*([\d.]+)\s*分\)\s*(.*)$/);
   const opts=lines.filter(l=>/^[A-H]\.\s/.test(l));
   const mine=(q.querySelector('.stuAnswerContent')?.innerText||'').trim();
   const right=!!q.querySelector('.marking_dui'), wrong=!!q.querySelector('.marking_cuo');
   return {no:m?+m[1]:null, type:m?m[2]:'', score:m?+m[3]:null, stem:m?m[4].replace(/（[\d.]+）$/,''):'', opts, mine, right:right&&!wrong};
 });
 return JSON.stringify(qs);
})()
"""
d = json.loads(c.eval(js))
json.dump(d, open(f"{tag}_review.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("REVIEW", len(d), "wrong:", [q["no"] for q in d if not q["right"]])
c.close()

# 关闭本次考试的页面
for tt in targets():
    if tt.get("type") != "page": continue
    u = tt.get("url", "")
    if any(k in u for k in ("reVersionPaperMarkContentNew", "/exam/test/look", "reVersionTestStartNew", "exam/preview", "examcode/examnotes")):
        try: http("/json/close/" + tt["id"]); print("closed", tt.get("title", "")[:20])
        except Exception as e: print("close fail", e)
