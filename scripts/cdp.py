# -*- coding: utf-8 -*-
"""极简 CDP 客户端：list / newtab / nav / eval
用法:
  python cdp.py list
  python cdp.py newtab <url>
  python cdp.py nav <target关键字> <url>
  python cdp.py eval <target关键字> <js表达式文件或字符串>
"""
import sys, json, time, urllib.request, socket

def http(path, method="GET"):
    # 绕过系统代理（urllib 默认读环境变量）
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request("http://127.0.0.1:9222" + path, method=method)
    return op.open(req, timeout=10).read().decode("utf-8")

def targets():
    return json.loads(http("/json"))

def find(key):
    ts = [t for t in targets() if t.get("type") == "page"]
    for t in ts:
        if key and (key in t.get("url", "") or key in t.get("title", "")):
            return t
    return None

import websocket
class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=30, suppress_origin=True)
        self.i = 0
    def send(self, method, **params):
        self.i += 1
        self.ws.send(json.dumps({"id": self.i, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.i:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})
    def eval(self, expr, awaitPromise=True):
        r = self.send("Runtime.evaluate", expression=expr, returnByValue=True,
                      awaitPromise=awaitPromise, userGesture=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("text") + " " + str(r["exceptionDetails"].get("exception", {}).get("description", ""))[:500])
        return r.get("result", {}).get("value")
    def close(self):
        try: self.ws.close()
        except Exception: pass

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for t in targets():
            if t.get("type") in ("page", "iframe"):
                print(t.get("type"), t.get("url", "")[:120], "|", (t.get("title") or "")[:40], "|", t.get("id"))
        return
    if cmd == "newtab":
        url = sys.argv[2]
        r = json.loads(http("/json/new?" + urllib.request.quote(url, safe=""), method="PUT"))
        print("new tab:", r.get("id"), r.get("url"))
        time.sleep(2)
        return
    if cmd == "nav":
        key, url = sys.argv[2], sys.argv[3]
        t = find(key) or sys.exit(f"target not found: {key}")
        c = CDP(t["webSocketDebuggerUrl"]); c.send("Page.navigate", url=url); c.close()
        print("navigated", url)
        return
    if cmd == "eval":
        key = sys.argv[2]
        src = sys.argv[3]
        if src.startswith("@"):
            src = open(src[1:], encoding="utf-8").read()
        t = find(key) or sys.exit(f"target not found: {key}")
        c = CDP(t["webSocketDebuggerUrl"])
        v = c.eval(src)
        c.close()
        print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        return

if __name__ == "__main__":
    main()
