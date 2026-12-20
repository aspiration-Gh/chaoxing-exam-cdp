# -*- coding: utf-8 -*-
"""进入指定 examId 的考试：打开 examnotes -> 同意 -> 进入考试 -> 确认。
用法: python enter_exam.py <examId> [--config config.json]
配置项(courseId/classId/cpi)从 config.json 读，缺省会从命令行环境变量 CHX_COURSE/CHX_CLASS/CHX_CPI 读。
输出 STATUS CAPTCHA（需你手动拖滑块） 或 IN_EXAM（已进入答题页）"""
import sys, os, json, time, urllib.request
from cdp import CDP, http, find

def load_cfg(cfg_path=None):
    p = cfg_path or os.environ.get("CHX_CONFIG") or "config.json"
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {}

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python enter_exam.py <examId> [--config config.json]")
    exam_id = sys.argv[1]
    cfg_path = None
    if "--config" in sys.argv:
        cfg_path = sys.argv[sys.argv.index("--config") + 1]
    cfg = load_cfg(cfg_path)
    course = cfg.get("courseId") or os.environ.get("CHX_COURSE", "")
    clazz = cfg.get("classId") or os.environ.get("CHX_CLASS", "")
    cpi = cfg.get("cpi") or os.environ.get("CHX_CPI", "")
    if not (course and clazz and cpi):
        sys.exit("缺少 courseId/classId/cpi：填 config.json 或设 CHX_COURSE/CHX_CLASS/CHX_CPI")

    url = f"https://mooc1.chaoxing.com/exam-ans/exam/test/examcode/examnotes?courseId={course}&classId={clazz}&examId={exam_id}&cpi={cpi}"
    r = json.loads(http("/json/new?" + urllib.request.quote(url, safe=""), method="PUT"))
    print("tab", r["id"])
    time.sleep(4)
    t = None
    for _ in range(10):
        t = find("examnotes")
        if t: break
        time.sleep(1)
    if not t:
        sys.exit("examnotes tab not found")
    c = CDP(t["webSocketDebuggerUrl"])
    c.eval("document.querySelector('.face_agreement')?.click()")
    time.sleep(0.8)
    c.eval("document.querySelector('#startBtn')?.click()")
    time.sleep(2)
    btn = c.eval("(() => {const b=document.querySelector('#tabIntoexam2'); if(b){b.click(); return 'clicked';} return 'no-cfm-btn';})()")
    print("confirm:", btn)
    for i in range(6):
        time.sleep(2)
        txt = c.eval("document.body.innerText")
        if "请完成安全验证" in txt:
            print("STATUS CAPTCHA"); return
        u = c.eval("location.href")
        if "reVersionTestStartNew" in u:
            print("STATUS IN_EXAM"); print("URL:", u[:120]); return
    print("URL:", c.eval("location.href")[:120])
    print("STATUS OTHER")

if __name__ == "__main__":
    main()
