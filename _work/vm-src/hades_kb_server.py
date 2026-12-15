#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades 知识库 HTTP 服务（零第三方依赖，仅标准库）

设计目标：给 QQ 机器人（NeroNet / OneBot v11）在**本地回环**上提供查询接口。
只监听 127.0.0.1，不对外网暴露；带 Bearer Token 鉴权。

启动：
    python3 hades_kb_server.py --port 8137 --token <TOKEN>

接口：
    GET  /health                      健康检查（无需鉴权）
    GET  /stats                       库规模
    GET  /search?q=...&game=&limit=    检索并返回结构化证据
    GET  /answer?q=...&game=&limit=    直接返回给群友看的回答正文（纯文本）
    GET  /entry?id=...&game=           按 Id 取全部语言文案
    GET  /code?ident=...&lines=        标识符 → 文件:行 上下文
    GET  /file?path=...&start=&lines=  读原文文件
    POST /batch                        {"queries":[...]} 批量检索（一次问多个）

鉴权：除 /health 外，均需 `Authorization: Bearer <TOKEN>`
      或 `?token=<TOKEN>`。
"""
import argparse, json, os, re, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote

KB_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KB_DIR)

import kb as kbmod
from kb import KB
from hades_answer import answer as build_answer, plain

# ---------------------------------------------------------------- 参数
DEFAULTS = {
    "host": "127.0.0.1",
    "port": 8137,
    "token": "",
    "max_limit": 20,
}
MAX_Q_LEN = 300
MAX_BODY = 64 * 1024

_KB_LOCAL = threading.local()


def get_kb():
    """每线程一个 KB 实例：sqlite3 连接不能跨线程共享。"""
    inst = getattr(_KB_LOCAL, "kb", None)
    if inst is None:
        inst = KB()
        _KB_LOCAL.kb = inst
    return inst


# ---------------------------------------------------------------- 业务
def do_health(_q):
    return {"ok": True, "service": "hades-kb", "version": "1.0.0", "ts": int(time.time())}


def do_stats(_q):
    return {"ok": True, "stats": get_kb().stats()}


def _norm_game(g):
    if not g or g in ("auto", "both", "all"):
        return None
    return g if g in ("hades1", "hades2") else None


def _norm_limit(v, cap):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return 6
    return max(1, min(n, cap))


def do_search(q):
    query = (q.get("q") or [""])[0].strip()[:MAX_Q_LEN]
    if not query:
        return {"ok": False, "error": "缺少参数 q"}
    game = _norm_game((q.get("game") or [""])[0])
    limit = _norm_limit((q.get("limit") or ["6"])[0], DEFAULTS["max_limit"])
    pack = get_kb().answer(query, game=game, limit=limit)

    texts, syms = [], []
    for s in pack["sources"]:
        if s["kind"] == "text":
            texts.append({
                "cite": s["cite"], "game": s["game"], "file": s["file"],
                "id": s["id"], "lang": s["lang"],
                "text": plain(s.get("snippet", ""))[:600],
            })
        else:
            syms.append({"cite": s["cite"], "game": s["game"],
                         "file": s["file"], "line": s["line"]})
    return {"ok": True, "query": query,
            "matched_glossary": pack.get("matched_glossary", []),
            "expanded_terms": pack.get("expanded_terms", []),
            "text": texts, "code": syms,
            "hit": bool(texts or syms)}


def do_answer(q):
    query = (q.get("q") or [""])[0].strip()[:MAX_Q_LEN]
    if not query:
        return {"ok": False, "error": "缺少参数 q"}
    game = _norm_game((q.get("game") or [""])[0])
    limit = _norm_limit((q.get("limit") or ["6"])[0], DEFAULTS["max_limit"])
    ans = build_answer(query, game=game, limit=limit)
    hit = bool(ans.get("citations"))
    return {"ok": True, "query": query, "hit": hit,
            "reply": ans["reply"], "citations": ans["citations"]}


def do_entry(q):
    eid = (q.get("id") or [""])[0].strip()[:120]
    if not eid:
        return {"ok": False, "error": "缺少参数 id"}
    game = _norm_game((q.get("game") or [""])[0])
    rows = get_kb().get_entry(eid, game=game)
    return {"ok": True, "id": eid, "count": len(rows), "rows": rows}


def do_code(q):
    ident = (q.get("ident") or [""])[0].strip()[:120]
    if not ident:
        return {"ok": False, "error": "缺少参数 ident"}
    lines = _norm_limit((q.get("lines") or ["40"])[0], 200)
    game = _norm_game((q.get("game") or [""])[0])
    r = get_kb().context(ident, lines=lines, game=game)
    if not r:
        hits = get_kb().grep(ident, game=game, limit=10)
        return {"ok": True, "found": bool(hits), "hits": hits}
    return {"ok": True, "found": True, "path": r["path"],
            "start": r["start"], "end": r["end"],
            "matched_line": r.get("matched_line"), "content": r["content"]}


def do_file(q):
    rel = (q.get("path") or [""])[0].strip()[:300]
    if not rel or ".." in rel:
        return {"ok": False, "error": "非法 path"}
    start = _norm_limit((q.get("start") or ["1"])[0], 100000)
    lines = _norm_limit((q.get("lines") or ["150"])[0], 500)
    game = _norm_game((q.get("game") or [""])[0])
    r = get_kb().read_file(rel, game=game, start=start, lines=lines)
    if not r:
        return {"ok": False, "error": "文件不存在"}
    return {"ok": True, **r}


ROUTES = {
    "/health": ("GET", do_health, False),
    "/stats": ("GET", do_stats, True),
    "/search": ("GET", do_search, True),
    "/answer": ("GET", do_answer, True),
    "/entry": ("GET", do_entry, True),
    "/code": ("GET", do_code, True),
    "/file": ("GET", do_file, True),
}


def do_batch(body):
    qs = body.get("queries") or []
    if not isinstance(qs, list):
        return {"ok": False, "error": "queries 必须是数组"}
    game = _norm_game(body.get("game"))
    limit = _norm_limit(body.get("limit", 5), DEFAULTS["max_limit"])
    out = []
    for item in qs[:10]:
        if isinstance(item, str):
            q = item
            g = game
        elif isinstance(item, dict):
            q = item.get("q") or ""
            g = _norm_game(item.get("game")) or game
        else:
            continue
        q = q.strip()[:MAX_Q_LEN]
        if not q:
            continue
        ans = build_answer(q, game=g, limit=limit)
        out.append({"q": q, "hit": bool(ans.get("citations")),
                    "reply": ans["reply"], "citations": ans["citations"]})
    return {"ok": True, "count": len(out), "results": out}


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = "HadesKB/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    def handle_one_request(self):
        """客户端提前断开（健康探测、探活超时）会让默认实现抛 ConnectionReset
        并打印整段 traceback，把 stderr 刷满。这里静默处理这类连接级异常。"""
        try:
            BaseHTTPRequestHandler.handle_one_request(self)
        except (ConnectionResetError, ConnectionAbortedError,
                BrokenPipeError, TimeoutError):
            self.close_connection = True

    # -- 工具 --
    def _send(self, code, payload, ctype="application/json; charset=utf-8"):
        if isinstance(payload, (dict, list)):
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        else:
            raw = str(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _authed(self, parsed, want_auth):
        if not want_auth or not DEFAULTS["token"]:
            return True
        hdr = self.headers.get("Authorization", "")
        tok = ""
        if hdr.startswith("Bearer "):
            tok = hdr[7:].strip()
        if not tok:
            tok = (parse_qs(parsed.query).get("token") or [""])[0]
        return tok == DEFAULTS["token"]

    def _handle(self, method):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        q = parse_qs(parsed.query)

        if path == "/batch":
            if method != "POST":
                return self._send(405, {"ok": False, "error": "仅支持 POST"})
            if not self._authed(parsed, True):
                return self._send(401, {"ok": False, "error": "unauthorized"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n > MAX_BODY:
                    return self._send(413, {"ok": False, "error": "body 过大"})
                body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            except Exception as e:
                return self._send(400, {"ok": False, "error": f"body 解析失败: {e}"})
            try:
                return self._send(200, do_batch(body))
            except Exception as e:
                return self._send(500, {"ok": False, "error": str(e)})

        route = ROUTES.get(path)
        if not route:
            return self._send(404, {"ok": False, "error": "未知接口",
                                    "routes": sorted(ROUTES) + ["/batch"]})
        want_method, fn, want_auth = route
        if method != want_method:
            return self._send(405, {"ok": False, "error": f"需要 {want_method}"})
        if not self._authed(parsed, want_auth):
            return self._send(401, {"ok": False, "error": "unauthorized"})
        try:
            return self._send(200, fn(q))
        except (BrokenPipeError, ConnectionResetError):
            raise
        except Exception as e:
            import traceback
            traceback.print_exc(file=sys.stderr)
            return self._send(500, {"ok": False, "error": str(e)})

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=DEFAULTS["host"])
    ap.add_argument("--port", type=int, default=DEFAULTS["port"])
    ap.add_argument("--token", default=os.environ.get("HADES_KB_TOKEN", ""))
    ap.add_argument("--max-limit", type=int, default=DEFAULTS["max_limit"])
    a = ap.parse_args()
    DEFAULTS["host"] = a.host
    DEFAULTS["port"] = a.port
    DEFAULTS["token"] = a.token
    DEFAULTS["max_limit"] = a.max_limit

    # 预热：提前加载 KB，避免首个请求慢
    t0 = time.time()
    st = get_kb().stats()
    print(f"[hades-kb] 库已加载 {time.time()-t0:.1f}s  "
          f"hades1={st['hades1']['text_entries']} hades2={st['hades2']['text_entries']}",
          flush=True)

    # 预热混合检索：模型 + 向量索引只加载一次，否则第一个提问要等好几秒
    t1 = time.time()
    hb = kbmod._hybrid_backend()
    hs = kbmod.hybrid_status()
    if hb:
        print(f"[hades-kb] 混合检索已就绪 {time.time()-t1:.1f}s（FTS5 + bge-m3 向量，RRF 1:2）",
              flush=True)
    else:
        print(f"[hades-kb] 混合检索未启用，退化为纯 FTS5：{hs['reason']}", flush=True)

    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    srv.daemon_threads = True
    auth = "已启用" if a.token else "未启用(仅回环可接受)"
    print(f"[hades-kb] 监听 http://{a.host}:{a.port}  鉴权:{auth}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[hades-kb] 退出", flush=True)


if __name__ == "__main__":
    main()
