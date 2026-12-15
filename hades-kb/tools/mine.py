# -*- coding: utf-8 -*-
"""
hades_mine —— 深度挖掘工具。

为什么要有它：
  现在 agent 手上有 search / recipe / dialog / source 四个工具，但它们**各自只查一次**。
  查到一半没结果，agent 就倾向收工说「不知道」。让它多轮自救，靠 prompt 约束是不可靠的。

  这个工具把「挖到底」变成一个**原子调用**：进来一个问题，出去一份证据链，
  中间不可能半途放弃。它自己会：
    1. 归一化问题（中文 → 游戏术语 + 英文标识符 + 编号）
    2. 三路检索（混合检索 / 结构化库 / 对话库）
    3. 把检索到的 Id 拿去读 Lua 源码：block → 追 InheritFrom → 抽数值字段
    4. 组织结论 + 证据 + 出处
    5. 挖到新事实就落库（data/mined.json），下次直接命中

设计原则：
  · 只报能追到文件和行号的事实，不推测
  · 挖不到的要说清楚「挖过哪些文件、还差什么」，不能只说「查不到」
  · 结论和证据分离：证据是原文片段，结论是从证据推出来的
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KB_DIR = os.path.dirname(HERE)
RAW = os.path.join(KB_DIR, "raw")
DATA = os.path.join(KB_DIR, "data")
INDEX = os.path.join(KB_DIR, "index")
TERM_MAP_PATH = os.path.join(INDEX, "term_map.json")

API = os.environ.get("HADES_KB_API", "http://127.0.0.1:8137")
TOKEN = os.environ.get("HADES_KB_TOKEN", "")
TIMEOUT = float(os.environ.get("HADES_KB_TIMEOUT", "30"))

# 值得抽出来念给玩家的数值字段（Hades 的 Lua 里高频出现）
NUMERIC_FIELDS = (
    "Damage", "Multiplier", "BaseValue", "BaseDamage", "MinMultiplier", "MaxMultiplier",
    "RarityBonus", "Cost", "Cooldown", "ChargeTime", "Duration", "Health", "Speed",
    "DamageRadius", "Range", "ChanceToHit", "Percent", "Value", "Amount",
    "StoreKeys", "MaxHealth", "Armor", "StunTime", "Uses", "Count",
)
# 条件/枚举字段（问机制时有用）
COND_FIELDS = ("GameStateRequirements", "InheritFrom", "RequiredTextLines",
               "RequiredFalseTextLines", "RequiredRooms", "RequiredMaxHealthFraction")

LAT = re.compile(r"[A-Za-z_][A-Za-z0-9_]{3,}")
STOP_IDS = {
    "true", "false", "then", "else", "elseif", "return", "local", "self",
    "function", "table", "string", "number", "math", "pairs", "ipairs",
    "DisplayName", "Description", "Name", "Id", "Game", "Lang",
}

_TERM = None
_NAMES = None


def _terms():
    global _TERM
    if _TERM is None:
        try:
            _TERM = json.load(open(TERM_MAP_PATH, encoding="utf-8"))
        except Exception:
            _TERM = {}
    return _TERM


def _names():
    """中文 DisplayName → 条目 Id 的倒排索引（由 tools/build_name_index.py 生成）。

    没有它的时候，「阿瑞斯之援要多少冥币」只能靠 term_map 拆出 Ares/Money/Currency，
    然后一路挖到 MoneyDrop 上。有了它，直接落到 AresShoutTrait。
    """
    global _NAMES
    if _NAMES is None:
        p = os.path.join(INDEX, "name_index.json")
        try:
            _NAMES = json.load(open(p, encoding="utf-8"))
        except Exception:
            _NAMES = {}
    return _NAMES


# 名字索引会把「伴偶」「双重祝福」这类词也命中的文本条目（如 RoomRewardHealDrop）抛出来，
# 拿它们去挖源码只会抽到无关数值，还把真正的 trait 挤下去。按 id 形态排个序。
_TRAIT_LIKE = re.compile(r'(Trait|Boon|Aspect|Upgrade|Skill|Effect|Buff|Debuff|Consumable)')


def name_hits(question, game=None):
    """问题里出现的游戏内中文名 → 对应的条目 Id。
    排序：像 trait 的优先，再按名字长度降序（越具体越优先）。"""
    idx = _names()
    if not idx:
        return []
    games = [game] if game in ("hades1", "hades2") else ["hades1", "hades2"]
    q = re.sub(r"\s+", "", question)
    hits = []
    for n in range(8, 2, -1):                 # 8 字到 3 字，长的先匹配
        for i in range(len(q) - n + 1):
            frag = q[i:i + n]
            for g in games:
                for eid in (idx.get(g, {}).get(frag) or []):
                    trait_like = 1 if _TRAIT_LIKE.search(eid) else 0
                    hits.append((trait_like, n, eid, g))
    hits.sort(key=lambda x: (-x[0], -x[1]))
    seen, out = set(), []
    for tl, n, eid, g in hits:
        if (g, eid) in seen:
            continue
        seen.add((g, eid))
        out.append(eid)
        if len(out) >= 8:
            break
    return out


# ── HTTP ────────────────────────────────────────────────────────────────
def _api(path, params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


# ── 源码访问 ────────────────────────────────────────────────────────────
def _scripts_dir(game):
    return os.path.join(RAW, game if game in ("hades1", "hades2") else "hades1", "Scripts")


def _iter_lua(game):
    d = _scripts_dir(game)
    if not os.path.isdir(d):
        return
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".lua"):
            yield fn, os.path.join(d, fn)


def _read(p):
    try:
        return open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        return ""


def _block_of(text, ident):
    """抓 `ident = {...}` 或 `function ident(...) ... end`，花括号/关键字配平。"""
    m = re.search(r"^\s*" + re.escape(ident) + r"\s*=\s*$", text, re.M)
    if not m:
        m = re.search(r"^\s*" + re.escape(ident) + r"\s*=\s*\{", text, re.M)
    if m:
        start = m.start()
        b = text.find("{", m.end() - 1)
        if b < 0:
            return None
        depth, i = 0, b
        while i < len(text):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
            i += 1
        return None
    m = re.search(r"^\s*function\s+" + re.escape(ident) + r"\b", text, re.M)
    if m:
        start = m.start()
        depth = 1
        i = m.end()
        for mm in re.finditer(r"\b(function|if|for|while|do|end)\b", text[i:]):
            if mm.group(1) == "end":
                depth -= 1
                if depth <= 0:
                    return text[start:i + mm.end()]
            else:
                depth += 1
        return None
    return None


def find_ident(ident, game, limit_files=None):
    """在源码里找标识符的块定义 → [(file, line, block)]

    同一个名字会在多个文件里出现：TraitData.lua 是**定义**（带数值），
    LootData / CodexData / BoonInfoScreenData 里是**引用**（只有个名字）。
    按文件名字母序遍历时，后者往往排在前面，于是拿到空块——这就是
    「伴偶菲迪持续多久」挖到 CodexData:38 而不是 TraitData:17957 的原因。

    所以收集若干个候选块，按块内数值字段数量降序，让真正的定义胜出。
    """
    out = []
    for fn, fp in _iter_lua(game):
        if limit_files and len(out) >= limit_files:
            break
        text = _read(fp)
        if ident not in text:
            continue
        blk = _block_of(text, ident)
        if blk:
            line = exact_line(text, ident) or (text[:text.find(ident)].count("\n") + 1)
            richness = len(re.findall(r"\b[A-Za-z_]\w*\s*=\s*-?\d", blk))
            out.append((richness, len(blk), fn, line, blk))
            if len(out) >= 8:
                break
    out.sort(key=lambda x: (-x[0], -x[1]))
    return [(fn, line, blk) for _, _, fn, line, blk in out]


def exact_line(text, ident):
    """精确定位 ident 定义所在行号（避免同文件多处出现时指到引用行）。"""
    for i, l in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*" + re.escape(ident) + r"\s*=\s*(\{|$)", l):
            return i
    return None


def grab_fields(block, fields):
    """从块里抽 字段 = 值（值可能是数字/字符串/小表）。"""
    got = {}
    for f in fields:
        m = re.search(r"\b" + re.escape(f) + r"\s*=\s*(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|[^,\n\}]+)", block)
        if m:
            got[f] = m.group(1).strip()[:120]
    return got


# 武器 / 技能的口语说法 → Lua 命名片段。
# 为什么需要：检索回来的 Id（Attack3、SpecialSet）多半是**文本条目**，
# 不是 Lua 标识符，拿去 find_ident 必然落空。真正要查的是 WeaponStaff / StaffSpecial 这种。
WEAPON_TERMS = {
    "手杖": "Staff", "杖": "Staff",
    "火炬": "Torch", "火把": "Torch", "炬": "Torch",
    "战斧": "Axe", "斧": "Axe",
    "双刃": "Dagger", "匕首": "Dagger", "刀": "Dagger",
    "银颅": "Lob", "银白之颅": "Lob", "颅": "Lob",
    "护手": "Fist", "拳": "Fist",
    "弓": "Bow", "矛": "Spear", "盾": "Shield", "剑": "Sword",
}
SKILL_TERMS = {
    "普通攻击": "Attack", "普攻": "Attack", "平A": "Attack", "普a": "Attack",
    "特殊攻击": "Special", "特攻": "Special", "特技": "Special", "特殊": "Special",
    "蓄力": "Charge", "冲刺": "Rush", "闪避": "Rush",
    "施法": "Cast", "法阵": "Cast",
}


def weapon_candidates(q):
    """从「杖1特攻」这种说法推出可以查源码的标识符。
    顺序有讲究：先试带技能的组合名（WeaponStaffSpecial），
    纯武器名（WeaponStaff）放最后——它一前缀匹配就会撞上 WeaponStaffSwing（普攻），
    问特攻却答普攻是最容易犯的错。"""
    ws = sorted({v for k, v in WEAPON_TERMS.items() if k in q})
    ss = sorted({v for k, v in SKILL_TERMS.items() if k in q})
    out = []
    for w in ws:
        for s in ss:
            out.extend(["Weapon" + w + s, w + s, w + s + "Set"])
        out.append("Weapon" + w)
    return out[:8]


def inherit_of(block):
    m = re.search(r"InheritFrom\s*=\s*\{([^}]*)\}", block)
    if not m:
        return []
    return [x.strip().strip('"\'') for x in m.group(1).split(",") if x.strip()]


def string_refs(block):
    """块里被引用的其他标识符：TraitName = "XxxTrait"、RequiredTrait = "Yyy" 之类。

    这是「多跳」的关键——纱线的问题就卡在这：
      AddSuperRarityBoost() 里写着 TraitName = "SuperTemporaryBoonRarityTrait"，
      不顺着这个字符串追下去，就永远停在一层，答不出数值。
    """
    out = []
    for m in re.finditer(r'"([A-Z][A-Za-z0-9_]{6,})"', block):
        s = m.group(1)
        if s not in out:
            out.append(s)
    return out[:6]


def find_prefix(prefix, game, limit=4):
    """找所有以 prefix 开头的顶层表。

    Hades II 的武器不是 `WeaponStaff`，而是 `WeaponStaffSwing` / `WeaponStaffSwing2` …，
    精确匹配永远落空。前缀匹配让「杖」这种只知道武器名的提问也能落到源码层。
    """
    out = []
    pat = re.compile(r"^\s*(" + re.escape(prefix) + r"[A-Za-z0-9_]*)\s*=\s*$", re.M)
    for fn, fp in _iter_lua(game):
        text = _read(fp)
        if prefix not in text:
            continue
        for m in pat.finditer(text):
            name = m.group(1)
            blk = _block_of(text, name)
            if blk:
                line = text[:m.start()].count("\n") + 1
                out.append((name, fn, line, blk))
                if len(out) >= limit:
                    return out
    return out


def find_callers(ident, game, limit=6):
    """谁在调它／引用它 —— 判断一个效果到底属于哪个场景靠这个。

    例：AddSuperRarityBoost 的唯一调用点在 Interactables.lua 的 EurydiceBuff 里，
    说明它属于欧律狄刻的恩赐，跟阿里阿德涅的纱线不是一回事。
    """
    out = []
    for fn, fp in _iter_lua(game):
        text = _read(fp)
        if ident not in text:
            continue
        for i, l in enumerate(text.split("\n"), 1):
            if ident in l and "function " + ident not in l:
                out.append("%s:%d  %s" % (fn, i, l.strip()[:120]))
                if len(out) >= limit:
                    return out
    return out


# ── 候选生成 ────────────────────────────────────────────────────────────
def candidates(q, game):
    """从问题里抽出可以拿去查源码的候选标识符。"""
    cand = []
    term = _terms()
    # 1. 术语表：中文说法 → 英文术语
    for zh in sorted(term.keys(), key=len, reverse=True):
        if len(zh) >= 2 and zh in q:
            for en in term.get(zh, [])[:3]:
                cand.extend(LAT.findall(en))
    # 2. 问题里直接的英文标识符
    cand.extend(LAT.findall(q))
    # 3. 去掉停用词、去重保序
    seen, out = set(), []
    for c in cand:
        cl = c.lower()
        if cl in STOP_IDS or len(c) < 4:
            continue
        if cl in seen:
            continue
        seen.add(cl)
        out.append(c)
    return out[:14]


# ── 主流程 ──────────────────────────────────────────────────────────────
# 解锁/获取类问题的特征词。这类问题走源码深挖是错的路子——
# 条件链散在 TraitData / RequirementsData / 对话记录里，人工整理进 recipe_lib 的结构化条目
# 比现挖源码准得多（实测 L5 层 mine 只有 12.5%，answer 有 17.5%，两边都不行）。
UNLOCK_HINTS = ('怎么解锁', '怎么获得', '怎么开', '怎么拿', '怎么才能',
                '解锁条件', '需要什么条件', '如何获得', '如何解锁', '怎样才能',
                '怎么弄到', '怎么得到', '怎么入手')


def _try_recipe(question, game):
    """解锁类问题先问结构化配方库。返回 (text, sources) 或 (None, None)。"""
    if not any(k in question for k in UNLOCK_HINTS):
        return None, None
    try:
        sys.path.insert(0, HERE)
        from recipe_lookup import lookup, format_recipe
        r = lookup(question, game=game if game in ("hades1", "hades2") else None)
        if not r:
            return None, None
        return format_recipe(r), (r.get("sources") or [])
    except Exception as e:
        # 不静默吞掉：配方库挂了必须留下痕迹，否则会以为「查过了没有」
        if os.environ.get("HADES_MINE_DEBUG"):
            import traceback
            traceback.print_exc()
        return "【配方库异常】%s: %s" % (type(e).__name__, e), []


def mine(question, game=None, depth=3, want_save=True):
    t0 = time.time()
    searched = []          # 挖过什么（给人看的痕迹）
    evidence = []          # 证据（带出处）
    facts = []             # 从源码抽出的事实
    ids_seen = []          # 用过的标识符
    recipe_text, recipe_srcs = _try_recipe(question, game)
    if recipe_text:
        searched.append("解锁类：命中结构化配方库（条件链已展开）")

    # ── S1. 三路检索 ────────────────────────────────────────────────────
    params = {"q": question, "limit": 8}
    if game in ("hades1", "hades2"):
        params["game"] = game
    d = _api("/search", params)
    text_hits = []
    if d and d.get("ok"):
        text_hits = d.get("text") or []
        searched.append("混合检索：命中 %d 条文本证据" % len(text_hits))
        for t in text_hits[:6]:
            evidence.append({
                "src": "%s %s" % (t["game"], t["file"]),
                "id": t["id"],
                "text": (t.get("text") or "")[:200],
            })
    else:
        searched.append("混合检索：服务不可达或无结果")

    # 文本证据里的 Id 也是候选（这是最靠谱的线索）
    for t in text_hits:
        if t.get("id"):
            ids_seen.append(t["id"])

    # 决定查哪一代
    games = [game] if game in ("hades1", "hades2") else ["hades1", "hades2"]

    cand = candidates(question, game)
    # 优先级从高到低：
    #   ① 中文名倒排索引命中的 Id（最准，「阿瑞斯之援」→ AresShoutTrait）
    #   ② 武器/技能推导（「杖1特攻」→ WeaponStaffSpecial）
    #   ③ 检索回来的文本条目 Id
    #   ④ term_map 拆出来的英文词
    nh = name_hits(question, game)
    wc = weapon_candidates(question)
    ordered = []
    for src in (nh, wc, ids_seen[:4], cand):
        for x in src:
            if x not in ordered:
                ordered.append(x)
    cand = ordered[:14]
    if nh:
        searched.append("中文名命中：%s" % "、".join(nh[:5]))
    if wc:
        searched.append("武器/技能推导：%s" % "、".join(wc[:4]))
    searched.append("候选标识符：%s" % ("、".join(cand) if cand else "（无）"))

    # ── S2. 源码深挖（BFS：多跳，顺着字符串引用往下追）──────────────
    checked_files = set()
    visited = set()
    queue = [(c, 0) for c in cand]        # (标识符, 跳数)
    MAX_NODES = 18
    nodes = 0

    while queue and nodes < MAX_NODES:
        ident, hop = queue.pop(0)
        key = ident.lower()
        if key in visited:
            continue
        visited.add(key)
        nodes += 1

        for g in games:
            blocks = find_ident(ident, g)
            hit_name = ident
            if not blocks:
                # 精确名找不到就按前缀找（WeaponStaff → WeaponStaffSwing…）
                pre = find_prefix(ident, g)
                if pre:
                    for name, fn, line, blk in pre[:2]:
                        checked_files.add("%s/%s" % (g, fn))
                        got = grab_fields(blk, NUMERIC_FIELDS)
                        if got:
                            facts.append({"kind": "field", "ident": name, "game": g,
                                          "file": fn, "line": line, "fields": got, "hop": hop})
                            evidence.append({
                                "src": "%s Scripts/%s:%d" % (g, fn, line),
                                "id": name,
                                "text": "前缀命中 %s 的定义" % ident,
                            })
                    continue
                continue
            fn, line, blk = blocks[0]
            checked_files.add("%s/%s" % (g, fn))
            evidence.append({
                "src": "%s Scripts/%s:%d" % (g, fn, line),
                "id": ident,
                "text": ("定义块 %d 字符 · 第 %d 跳" % (len(blk), hop)),
            })

            got = grab_fields(blk, NUMERIC_FIELDS)
            if got:
                facts.append({"kind": "field", "ident": ident, "game": g,
                              "file": fn, "line": line, "fields": got, "hop": hop})

            # 继承链（最多 depth 层）
            chain = inherit_of(blk)
            level = 0
            seen_par = set()
            while chain and level < depth:
                nxt = []
                for parent in chain:
                    if parent in seen_par:
                        continue
                    seen_par.add(parent)
                    pblocks = find_ident(parent, g)
                    if not pblocks:
                        continue
                    pfn, pline, pblk = pblocks[0]
                    checked_files.add("%s/%s" % (g, pfn))
                    pgot = grab_fields(pblk, NUMERIC_FIELDS)
                    if pgot:
                        facts.append({"kind": "inherit", "parent": parent, "of": ident,
                                      "game": g, "file": pfn, "line": pline,
                                      "fields": pgot, "hop": hop})
                        evidence.append({
                            "src": "%s Scripts/%s:%d" % (g, pfn, pline),
                            "id": parent,
                            "text": "父表（%s 继承自它）" % ident,
                        })
                    nxt.extend(inherit_of(pblk))
                chain = nxt
                level += 1

            # 顺着字符串引用往下追一格（这是挖到数值的关键一跳）
            if hop < 2:
                for ref in string_refs(blk):
                    if ref.lower() not in visited:
                        queue.append((ref, hop + 1))

            # 它被谁引用（判断这个效果属于哪个场景）
            if hop == 0:
                callers = find_callers(ident, g)
                if callers:
                    facts.append({"kind": "callers", "ident": ident, "game": g,
                                  "lines": callers, "hop": hop})
            break        # 找到一个就够，别把两代混在一起

    searched.append("源码：检查了 %d 个文件，追了 %d 个标识符、最多 %d 跳"
                    % (len(checked_files), nodes, 2))

    # ── S3. 组织结论 ────────────────────────────────────────────────────
    # 排序：先第 0 跳（直接命中问题的那层），再第 1 跳；第 2 跳只在前面都没数值时才露头。
    # 否则多跳会把答案埋掉 —— 实测「纱线」那次追出 15 条结论，真正有用的只有第一条。
    zero, hop1, hop2 = [], [], []
    callers_out = []
    for f in facts:
        if f["kind"] == "callers":
            callers_out = f["lines"]
            continue
        items = "；".join("%s=%s" % (k, _flatten(v)) for k, v in list(f["fields"].items())[:6])
        hop = f.get("hop", 0)
        if f["kind"] == "field":
            line = "%s（%s:%d）：%s" % (f["ident"], f["file"], f["line"], items)
        else:
            line = "%s 继承自 %s（%s:%d）：%s" % (f["of"], f["parent"], f["file"], f["line"], items)
        (zero if hop == 0 else hop1 if hop == 1 else hop2).append(line)

    concl = list(zero)[:4]
    if not concl:
        concl = hop1[:4]
    if not concl:
        concl = hop2[:3]

    # 解锁类：配方库的条件链优先于源码字段（那是人工整理并展开过 3 层的）
    if recipe_text:
        body = re.sub(r'\n{2,}', '\n', recipe_text).strip()
        concl = ["【配方库】\n" + body[:1200]] + concl
        for s in recipe_srcs[:3]:
            evidence.append({"src": s, "id": "recipe", "text": "配方库条件链"})

    # ── S4. 落库 ────────────────────────────────────────────────────────
    recorded = None
    if want_save and facts and concl:
        try:
            recorded = _save(question, game, concl, evidence, searched)
        except Exception as e:
            searched.append("落库失败：%s" % e)

    return {
        "question": question,
        "game": game or "both",
        "conclusion": concl,
        "evidence": evidence,
        "searched": searched,
        "recorded": recorded,
        "elapsed_ms": int((time.time() - t0) * 1000),
        "ok": bool(concl),
    }


def _flatten(v):
    """把 `{ RareBonus = 1, EpicBonus = 0.25 }` 压成一行，便于念给玩家听。"""
    v = v.strip()
    if v.startswith("{"):
        inner = v.strip("{}")
        pairs = re.findall(r"(\w+)\s*=\s*([^,\n\}]+)", inner)
        if pairs:
            return "{" + ", ".join("%s=%s" % (k, x.strip()) for k, x in pairs) + "}"
    return v


def _save(question, game, concl, evidence, searched):
    """把挖到的结论落进 data/mined.json，格式与 data/*.json 一致（{_readme, entries:[...]}），
    这样 merge_faq.py 能直接吸收。

    自动条目带 auto=true，人工复核时可以一眼分出来。上限 200 条，超了丢最老的。"""
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, "mined.json")
    try:
        doc = json.load(open(p, encoding="utf-8"))
        if not isinstance(doc, dict) or "entries" not in doc:
            doc = {"_readme": "", "entries": []}
    except Exception:
        doc = {
            "_readme": ("由 hades_mine 自动挖掘写入。每条都能追到文件行号，"
                        "但措辞是机器生成的，人工复核后建议改写成正式条目。"),
            "entries": [],
        }

    entries = doc.get("entries") or []
    # 同一个问题不重复堆，替换旧的
    qkey = question.strip()[:40]
    entries = [e for e in entries if (e.get("aliases") or [""])[0] != qkey]

    srcs = ["%s %s" % (e["src"], e["id"]) for e in evidence[:5]]
    entries.append({
        "id": "mined_%d" % int(time.time()),
        "title": question[:60],
        "kind": "深挖结论",
        "game": game or "both",
        "aliases": [qkey, question[:30]],
        "answer": "（自动挖掘，待人工复核）\n\n" + "\n".join("· " + c for c in concl),
        "sources": srcs,
        "auto": True,
        "mined_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    })
    doc["entries"] = entries[-200:]
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    return p


def format_mine(r):
    """把结果渲染成给 agent 看的文本。"""
    L = []
    L.append("【深挖：%s】" % r["question"])
    L.append("耗时 %d ms｜%s" % (r["elapsed_ms"], r["game"]))
    L.append("")
    if r["conclusion"]:
        L.append("== 结论（都可追到文件和行号）==")
        for c in r["conclusion"]:
            L.append("· " + c)
        L.append("")
    L.append("== 证据 ==")
    for e in r["evidence"][:10]:
        L.append("[%s] %s" % (e["id"], e["src"]))
        if e.get("text"):
            L.append("    %s" % e["text"][:160])
    L.append("")
    L.append("== 挖过哪里 ==")
    for s in r["searched"]:
        L.append("· " + s)
    if r["recorded"]:
        L.append("")
        L.append("已落库：%s（下次同样的问题直接命中）" % r["recorded"])
    if not r["ok"]:
        L.append("")
        L.append("⚠ 这次没挖到确定的数值/定义。上面「挖过哪里」是完整痕迹——")
        L.append("  回答时把它讲出来（查过哪些文件、还差什么），不要只说「查不到」。")
    return "\n".join(L)
