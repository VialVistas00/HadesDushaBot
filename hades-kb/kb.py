#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades 知识库检索器 —— 机器人（QQ / DSH）唯一入口。

设计：
  · 文本检索走 SQLite FTS5（预分词：拉丁词元 + 中文 2-gram），字段加权 eid > inherit > text
  · 中文提问先经 term_map（核心词表 + 双语文本自动对齐）扩成英文术语，再并查
  · 代码检索走 symbol 索引（Lua 表/函数）+ 原始文件 grep
  · 所有结果带可核验引用：game / file / Id 或 file:line

命令行：
  python kb.py stats
  python kb.py search "宙斯 闪电 祝福" [--game hades2] [--limit 8] [--json]
  python kb.py entry "ZeusWeaponBoon"
  python kb.py grep  "ZeusLightningBolt" [--game hades1] [--limit 40]
  python kb.py sym   "ZeusUpgrade"
  python kb.py ctx   "ZeusUpgrade" [--lines 40]
  python kb.py file  "Scripts/TraitData.lua" [--start 1 --lines 120]
"""
import json, re, sqlite3, sys, os, threading
from pathlib import Path

KB_DIR = Path(__file__).resolve().parent
RAW = KB_DIR / "raw"
DB = KB_DIR / "index" / "kb.sqlite"
TERM_MAP_PATH = KB_DIR / "index" / "term_map.json"

LAT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
CJK_RUN = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]+')
KANA_RUN = re.compile(r'[\u3040-\u30ff\uac00-\ud7af]+')
PREF_LANG = ("zh-CN", "en", "zh-TW")

# 泛用词：几乎每个条目都出现，命中不加权
STOPWORDS = {
    "trait", "traits", "boon", "boons", "weapon", "attack", "special", "cast",
    "upgrade", "item", "items", "name", "description", "display", "text", "title",
    "base", "default", "the", "and", "for", "with", "level", "data", "lua",
}

# 中文提问里的疑问/口语成分：不参与检索，否则会命中大量无关对话
ZH_NOISE = (
    "怎么", "怎样", "如何", "什么", "为什么", "为何", "哪些", "哪个", "哪里", "多少",
    "是不是", "有没有", "能不能", "可不可以", "请问", "我想知道", "我想问", "告诉",
    "一下", "可以", "需要", "应该", "是不是", "是不是", "我", "你", "它", "的", "了",
    "吗", "呢", "吧", "啊", "呀", "这", "那", "是", "有", "和", "与", "或", "在",
    "用", "怎么用", "作用", "效果", "获得", "拿到", "触发", "条件", "机制", "区别",
)


def strip_noise(q: str) -> str:
    s = q
    for w in sorted(ZH_NOISE, key=len, reverse=True):
        s = s.replace(w, " ")
    return s


def load_term_map():
    if TERM_MAP_PATH.exists():
        try:
            return json.loads(TERM_MAP_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


TERM_MAP = load_term_map()
# 最长匹配优先的中文键（避免"宙"抢先于"宙斯"）
TERM_KEYS = sorted(TERM_MAP.keys(), key=len, reverse=True)


def tokenize_query(s: str):
    out = []
    for m in LAT.finditer(s):
        w = m.group(0).lower()
        if len(w) >= 2:
            out.append(w)
    for run in CJK_RUN.findall(s):
        if len(run) == 1:
            out.append(run)
        else:
            for i in range(len(run) - 1):
                out.append(run[i:i + 2])
    for run in KANA_RUN.findall(s):
        out.append(run)
    return out


def expand(q: str):
    """返回 (core, wide, idents, terms)
    core  = 用户原词（去噪后）的 n-gram
    terms = 命中的术语表英文词（高权重主题词）
    """
    q_clean = strip_noise(q)
    core = {t for t in tokenize_query(q_clean) if t not in STOPWORDS}
    wide = set()
    terms = []
    for zh in TERM_KEYS:
        if len(zh) < 2:
            continue
        if zh in q:
            ens = TERM_MAP.get(zh, [])
            terms.append((zh, ens))
            for en in ens:
                for t in tokenize_query(en):
                    if t not in STOPWORDS and t not in core:
                        wide.add(t)
    idents = [w.lower() for w in LAT.findall(q) if len(w) >= 4]
    return core, wide, idents, terms


def _text_overlaps(row, pool):
    """判断一条检索结果是否真的沾到主题词（英文词按词边界匹配，中文按子串）。"""
    if not pool:
        return False
    hay = ((row.get("eid") or "") + " " + (row.get("inherit") or "") + " "
           + (row.get("text") or ""))
    low = hay.lower()
    for t in pool:
        if not t:
            continue
        if re.search(r'[\u4e00-\u9fff]', t):
            if t in hay:
                return True
        else:
            # 英文按词边界，避免 "ice" 命中 "slice"
            if re.search(r'(?<![a-z0-9])' + re.escape(t) + r'(?![a-z0-9])', low):
                return True
    return False


_HYBRID = {"inst": None, "tried": False, "lock": threading.Lock(), "err": "未初始化"}


def hybrid_status():
    """诊断用：混合检索后端到底起没起来、为什么没起来。"""
    return {"ready": _HYBRID["inst"] is not None,
            "tried": _HYBRID["tried"], "reason": _HYBRID["err"]}


def _hybrid_backend():
    """懒加载混合检索后端（FTS5 + bge-m3 向量 RRF）。
    模型、索引任一缺失或加载失败都返回 None，调用方回落到纯 FTS5。
    环境变量 HADES_KB_HYBRID=0 可一键关闭，便于回滚。"""
    if _HYBRID["tried"]:
        return _HYBRID["inst"]
    with _HYBRID["lock"]:
        if _HYBRID["tried"]:
            return _HYBRID["inst"]
        _HYBRID["tried"] = True
        if os.environ.get("HADES_KB_HYBRID", "1").lower() not in ("1", "on", "true", "yes"):
            _HYBRID["err"] = "已按 HADES_KB_HYBRID 关闭"
            return None
        idx = KB_DIR / "index" / "vec.hnsw"
        mdl = KB_DIR / "models" / "bge-m3"
        if not idx.exists():
            _HYBRID["err"] = f"缺向量索引 {idx}"
            return None
        if not mdl.exists():
            _HYBRID["err"] = f"缺模型 {mdl}"
            return None
        try:
            from tools.hybrid_search import HybridKB
            inst = HybridKB()
            inst.meta                      # 触发索引加载，加载不了就在这里失败
            inst.model                     # 模型也一起预热，否则第一个提问要等好几秒
            _HYBRID["inst"] = inst
            _HYBRID["err"] = "ok"
        except Exception as e:
            _HYBRID["inst"] = None
            _HYBRID["err"] = f"{type(e).__name__}: {e}"
    return _HYBRID["inst"]


class KB:
    def __init__(self, db: Path = DB):
        if not db.exists():
            raise SystemExit(f"索引不存在：{db}")
        self.con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row

    # ------------------------------------------------------------ 文本
    @staticmethod
    def _fts_expr(tokens):
        return " OR ".join('"%s"' % t.replace('"', '').replace('*', '')
                           for t in tokens if t)

    def _query(self, tokens, game, lang, exclude_games, cap=600):
        expr = self._fts_expr(tokens)
        if not expr:
            return []
        where = ["entry_fts MATCH ?"]
        args = [expr]
        if game:
            where.append("e.game = ?")
            args.append(game)
        if lang:
            where.append("e.lang = ?")
            args.append(lang)
        for g in exclude_games:
            where.append("e.game != ?")
            args.append(g)
        sql = f"""
            SELECT e.id AS rid, e.game, e.lang, e.file, e.eid, e.inherit, e.text,
                   bm25(entry_fts, 10.0, 4.0, 1.0, 1.0) AS bm
            FROM entry_fts JOIN entry e ON e.id = entry_fts.rowid
            WHERE {' AND '.join(where)}
            ORDER BY bm LIMIT {cap}
        """
        try:
            return [dict(r) for r in self.con.execute(sql, args)]
        except sqlite3.OperationalError:
            return []

    def search_text(self, q, game=None, lang=None, limit=10,
                    exclude_games=(), min_hits=1):
        core, wide, idents, terms = expand(q)
        if not core and not wide and not idents:
            return []
        acc = {}

        def add(rows, weight):
            for k, r in enumerate(rows):
                rid = r["rid"]
                s = weight / (1.0 + k * 0.03)
                cur = acc.get(rid)
                if cur is None:
                    r["score"] = s
                    r["hits"] = 1
                    acc[rid] = r
                else:
                    cur["score"] += s
                    cur["hits"] += 1

        # 主题词（术语表命中）权重最高
        add(self._query(core, game, lang, exclude_games), 14.0)
        add(self._query(wide, game, lang, exclude_games), 8.0)
        for ident in idents[:2]:
            add(self._query([ident], game, lang, exclude_games), 25.0)

        # 术语精确加分：条目必须同时含该术语的所有英文词
        for zh, ens in terms[:3]:
            toks = []
            for en in ens[:1]:
                toks.extend(t for t in tokenize_query(en) if t not in STOPWORDS)
            if toks:
                add(self._query(toks, game, lang, exclude_games), 18.0)

        rows = [r for r in acc.values() if r["hits"] >= min_hits]
        pref = {l: i for i, l in enumerate(PREF_LANG)}

        # ---- 相关性闸门 ----
        # 只靠零散 2-gram 命中、且没有任何主题信号（术语词 / 英文标识符）的结果视为噪声。
        # 例："特斯拉""不存在的词xyz" 会因汉字的字符对巧合命中，但主题分很低。
        if rows:
            has_topic = bool(wide) or bool(idents) or bool(
                [1 for zh in TERM_KEYS if len(zh) >= 2 and zh in q])
            # 主题分 = 由 wide(8.0) / ident(25.0) / 术语(18.0) 贡献的权重之和
            topic_pool = set()
            for t in wide:
                topic_pool.add(t)
            for ident in idents[:2]:
                topic_pool.add(ident)
            for zh, ens in terms[:3]:
                for en in ens[:1]:
                    for t in tokenize_query(en):
                        if t not in STOPWORDS:
                            topic_pool.add(t)

            if has_topic:
                # 有主题信号时：要求结果里至少有一条能对得上主题池，否则整批丢弃
                kept = [r for r in rows if _text_overlaps(r, topic_pool)]
                if not kept:
                    rows = []
                else:
                    # 主题命中的结果整体优于纯 n-gram 命中
                    rows = kept
            else:
                # 完全没有主题信号：只保留分数足够高的（多词命中的长查询才允许通过）
                top = max(r["score"] for r in rows)
                rows = [r for r in rows if r["score"] >= top * 0.55 and r["hits"] >= 2]

        # 语言优先：非偏好语言整体下沉（不是简单排序，而是分级）
        def rank(r):
            lang_pen = 1000.0 if r["lang"] not in PREF_LANG else 0.0
            return (-(r["score"] - lang_pen), pref.get(r["lang"], 9))
        rows.sort(key=rank)
        seen, out = set(), []
        for r in rows:
            key = (r["game"], r["eid"])
            if key in seen:
                continue
            seen.add(key)
            out.append(r)
            if len(out) >= limit:
                break
        return out

    def get_entry(self, eid, game=None):
        sql = "SELECT game, lang, file, eid, inherit, text FROM entry WHERE eid = ?"
        args = [eid]
        if game:
            sql += " AND game = ?"
            args.append(game)
        sql += " ORDER BY lang"
        return [dict(r) for r in self.con.execute(sql, args)]

    # ------------------------------------------------------------ 代码
    def symbols(self, name, game=None, limit=30, exact=False):
        if exact:
            sql = "SELECT game, file, kind, name, line FROM symbol WHERE lname = ?"
            args = [name.lower()]
        else:
            sql = "SELECT game, file, kind, name, line FROM symbol WHERE lname LIKE ?"
            args = [f"%{name.lower()}%"]
        if game:
            sql += " AND game = ?"
            args.append(game)
        sql += " LIMIT ?"
        args.append(limit)
        return [dict(r) for r in self.con.execute(sql, args)]

    def grep(self, pattern, game=None, limit=40, regex=False):
        try:
            pat = re.compile(pattern if regex else re.escape(pattern), re.I)
        except re.error:
            return []
        hits = []
        for g in ([game] if game else ["hades2", "hades1"]):
            base = RAW / g
            if not base.exists():
                continue
            for path in sorted(base.rglob("*")):
                if not path.is_file() or path.suffix.lower() not in (
                        ".lua", ".sjson", ".txt", ".csv"):
                    continue
                try:
                    with open(path, encoding="utf-8-sig", errors="replace") as f:
                        for no, line in enumerate(f, 1):
                            if pat.search(line):
                                hits.append({"game": g,
                                             "file": path.relative_to(base).as_posix(),
                                             "line": no,
                                             "text": line.rstrip("\n")[:400]})
                                if len(hits) >= limit:
                                    return hits
                except Exception:
                    continue
        return hits

    def read_file(self, rel, game=None, start=1, lines=120):
        for g in ([game] if game else ["hades2", "hades1"]):
            p = RAW / g / rel
            if p.is_file():
                out, last = [], start
                with open(p, encoding="utf-8-sig", errors="replace") as f:
                    for no, line in enumerate(f, 1):
                        if no < start:
                            continue
                        if no >= start + lines:
                            break
                        out.append(f"{no:>6}\t{line.rstrip(chr(10))}")
                        last = no
                return {"game": g, "path": f"{g}/{rel}", "start": start,
                        "end": last, "content": "\n".join(out)}
        return None

    def context(self, ident, lines=40, game=None):
        hits = self.grep(ident, game=game, limit=1)
        if not hits:
            return None
        h = hits[0]
        sym = [s for s in self.symbols(ident, game=h["game"], limit=10, exact=True)
               if s["file"] == h["file"]]
        start = max(1, (sym[0]["line"] if sym else h["line"]) - 2)
        r = self.read_file(h["file"], game=h["game"], start=start, lines=lines)
        if r:
            r["matched_line"] = h["line"]
        return r

    # ------------------------------------------------------------ 组装检索包
    def _retrieve(self, question, game=None, limit=8):
        """优先走混合检索（FTS5 + bge-m3 向量 RRF），不可用时回落到纯 FTS5。
        返回值统一为 [{game,eid,lang,file,inherit,text,...}]。"""
        hb = _hybrid_backend()
        if hb is not None:
            try:
                rows = hb.search(question, k=limit, game=game)
                if rows:
                    return rows
            except Exception:
                pass          # 向量侧出任何问题都静默回落，不能拖垮问答
        return self.search_text(question, game=game, limit=limit)

    def answer(self, question, game=None, limit=8, with_code=True):
        texts = self._retrieve(question, game=game, limit=limit)
        sources = []
        for t in texts:
            score = t.get("score", t.get("rrf", 0.0))
            sources.append({
                "kind": "text",
                "cite": f"[{t['game']}] {t['file']} :: {t['eid']} ({t['lang']})",
                "game": t["game"], "file": t["file"], "id": t["eid"],
                "inherit": t.get("inherit", ""), "snippet": t["text"][:800],
                "score": round(float(score), 4), "lang": t["lang"],
                "fts_rank": t.get("fts_rank"), "vec_rank": t.get("vec_rank"),
            })
        if with_code:
            _, wide, idents, terms = expand(question)
            cand = list(idents) + [w for w in sorted(wide) if len(w) >= 4][:6]
            seen = set()
            for ident in cand:
                if ident in seen:
                    continue
                seen.add(ident)
                for s in self.symbols(ident, game=game, limit=2, exact=False):
                    sources.append({
                        "kind": "symbol",
                        "cite": f"[{s['game']}] {s['file']}:{s['line']} :: {s['kind']} {s['name']}",
                        "game": s["game"], "file": s["file"], "line": s["line"],
                        "name": s["name"],
                    })
        return {"question": question, "game": game or "hades1+hades2",
                "expanded_terms": sorted(expand(question)[1])[:12],
                "matched_glossary": [t[0] for t in expand(question)[3]][:8],
                "sources": sources}

    def stats(self):
        r = {}
        for row in self.con.execute("SELECT game, COUNT(*) c FROM entry GROUP BY game"):
            r[row["game"]] = {"text_entries": row["c"]}
        for row in self.con.execute("SELECT game, COUNT(*) c FROM symbol GROUP BY game"):
            r.setdefault(row["game"], {})["symbols"] = row["c"]
        for row in self.con.execute("SELECT game, COUNT(*) c FROM file GROUP BY game"):
            r.setdefault(row["game"], {})["files"] = row["c"]
        r["terms"] = len(TERM_MAP)
        r["langs"] = sorted({row["lang"] for row in self.con.execute(
            "SELECT DISTINCT lang FROM entry")})
        return r


def _argval(args, name):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            v = args[i + 1]
            del args[i:i + 2]
            return v
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    args = sys.argv[2:]
    game = _argval(args, "--game")
    limit = _argval(args, "--limit")
    limit = int(limit) if limit else None
    as_json = "--json" in args
    if as_json:
        args.remove("--json")

    kb = KB()
    if cmd == "stats":
        print(json.dumps(kb.stats(), ensure_ascii=False, indent=1))
    elif cmd == "search":
        q = " ".join(args)
        out = kb.answer(q, game=game, limit=limit or 8)
        if as_json:
            print(json.dumps(out, ensure_ascii=False, indent=1))
        else:
            print(f"问题：{q}")
            print(f"扩展词：{out['expanded_terms']}")
            for i, s in enumerate(out["sources"], 1):
                print(f"\n[{i}] {s['cite']}")
                if s.get("snippet"):
                    print("    " + s["snippet"][:400].replace("\n", " "))
    elif cmd == "entry":
        print(json.dumps(kb.get_entry(args[0], game=game), ensure_ascii=False, indent=1))
    elif cmd == "grep":
        print(json.dumps(kb.grep(" ".join(args), game=game, limit=limit or 40),
                         ensure_ascii=False, indent=1))
    elif cmd == "sym":
        print(json.dumps(kb.symbols(args[0], game=game, limit=limit or 30),
                         ensure_ascii=False, indent=1))
    elif cmd == "file":
        start = _argval(args, "--start") or 1
        r = kb.read_file(args[0], game=game, start=int(start), lines=limit or 120)
        print(r["content"] if r else "NOT FOUND")
    elif cmd == "ctx":
        r = kb.context(args[0], lines=limit or 40, game=game)
        if r:
            print(f"--- {r['path']} ({r['start']}-{r['end']}) ---")
            print(r["content"])
        else:
            print("NOT FOUND")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
