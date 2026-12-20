# -*- coding: utf-8 -*-
"""在已打开的考试答题页里按 ans.json 自动勾选并翻页。
用法: python answer_exam.py ans_ch2.json reVersionTestStartNew
"""
import json, time, sys
from cdp import find, CDP

ans = json.load(open(sys.argv[1], encoding="utf-8"))
key = sys.argv[2] if len(sys.argv) > 2 else "reVersionTestStartNew"
t = find(key)
c = CDP(t["webSocketDebuggerUrl"])

def ev(src, tries=25):
    last = None
    for _ in range(tries):
        try:
            return c.eval(src)
        except Exception as e:
            last = e
            time.sleep(0.5)
    raise RuntimeError("eval failed: %s" % last)

def cur_num():
    v = ev("(document.querySelector('.questionLi .colorShallow')?.getAttribute('aria-label')||'').replace(/\\s+/g,' ')")
    return int(v.split(".")[0])

maxn = max(int(k) for k in ans)
seen = set()
for _ in range(60):
    n = cur_num()
    if str(n) not in ans:
        print("skip unknown", n); break
    want = ans[str(n)]
    ev("(() => {const q=document.querySelector('.questionLi'); const want=%s; for (const L of want.split('')) { const sp=[...q.querySelectorAll('.answerBg .num_option, .answerBg .num_option_dx')].find(s=>s.innerText.trim()===L); if(sp && !/check_answer/.test(sp.className)) sp.click(); } return 1; })()" % json.dumps(want))
    sel = json.loads(ev("JSON.stringify([...document.querySelectorAll('.questionLi .answerBg .num_option, .answerBg .num_option_dx')].filter(s=>/check_answer/.test(s.className)).map(s=>s.innerText.trim()).sort().join(''))"))
    print(n, "want", want, "sel", sel, "OK" if sel == "".join(sorted(want)) else "MISMATCH", flush=True)
    seen.add(n)
    if n >= maxn:
        break
    ev("(() => {const a=[...document.querySelectorAll('a')].find(a=>a.offsetParent && /下一题|交卷/.test(a.innerText)); if(a) a.click(); return 1;})()")
    time.sleep(0.4)
    for _ in range(24):
        try:
            if cur_num() != n:
                break
        except Exception:
            pass
        time.sleep(0.4)
print("done", sorted(seen))
