#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解锁配方推理器 v2：把散落在多张表里的条件链展开成"玩家照着做"的步骤。

修复点：
  1. 条件去重：同一字段只出现一次，值合并
  2. 递归深度受控，同一对话不重复展开
  3. 数值字段带上单位说明
  4. 输出分层清晰
"""
import json, os, re, sqlite3, sys
from pathlib import Path

KB = Path(os.environ.get("HADES_KB_DIR", r"D:\数据文件\项目\Hades杜莎bot\hades-kb"))
IDX = KB / "index"
GRAPH = IDX / "unlock_graph.json"
DB = IDX / "kb.sqlite"

FLAG_NAMES = {
    "AspectsUnlocked": "武器形态系统已开放（第一次通关后自动解锁）",
}

ROOM_NAMES = {
    "D_Boss01": "冥府大厅（击败哈迪斯、回到大厅之后才计入）",
    "D_Hub": "冥府大厅",
    "B_Boss01": "塔耳塔洛斯·复仇女神战",
    "C_Boss01": "阿斯福德·海德拉战",
    "F_Boss01": "极乐世界·忒修斯与弥诺陶洛斯战",
    "G_Boss01": "斯堤克斯·冥河摆渡战",
}

COSMETIC_NAMES = {
    "QuestLog": "委托日志（承包商 · Fated List of Minor Prophecies）",
    "FishingRod": "钓鱼竿（承包商）",
}

SCREEN_NAMES = {
    "WeaponUpgradeScreen": "武器形态界面（冥府大厅的武器架）",
    "MirrorScreen": "虚空之镜",
}

WEAPON_CN = {"SwordWeapon": "冥河之剑", "SpearWeapon": "永恒之矛", "ShieldWeapon": "埃癸斯之盾",
             "BowWeapon": "月石之弓", "FistWeapon": "马尔丰之拳", "GunWeapon": "伊格尼斯炮"}


class Recipe:
    def __init__(self):
        self.graph = json.loads(GRAPH.read_text(encoding="utf-8")) if GRAPH.exists() else {}
        self.con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row

    # ---------- 文本 ----------
    def text_of(self, eid, prefer=("zh-CN", "en")):
        rows = self.con.execute("SELECT lang, text FROM entry WHERE eid = ?", (eid,)).fetchall()
        by = {r["lang"]: r["text"] for r in rows}
        for lang in prefer:
            if lang in by:
                return by[lang]
        return next(iter(by.values())) if by else None

    def title_of(self, eid):
        t = self.text_of(eid)
        if not t:
            return None
        m = re.search(r'DisplayName:\s*([^|]+)', t)
        return self.clean(m.group(1)) if m else None

    @staticmethod
    def clean(s):
        if not s:
            return ""
        s = re.sub(r'\{[^}]*\}', '', s)
        s = re.sub(r'\$[\w\.]+', '', s)
        s = s.replace('\\n', ' ').replace('\n', ' ')
        return re.sub(r'\s{2,}', ' ', s).strip()

    def npc_cn(self, npc_id):
        m = re.match(r'NPC_([A-Za-z]+)', npc_id or '')
        if not m:
            return npc_id or ""
        base = m.group(1)
        return self.title_of(f"NPC_{base}") or self.title_of(base) or base

    # ---------- 定位 ----------
    def find_aspect(self, query, game="hades1"):
        items = self.graph.get(game, {}).get("aspects", [])
        q = (query or "").strip().lower()
        for a in items:
            if a["id"].lower() == q:
                return a
        for a in items:
            title = (self.title_of(a["id"]) or "").lower()
            if q and title and (q in title or title in q):
                return a
        return None

    # ---------- 条件渲染 ----------
    def merge_conditions(self, reqs):
        """同字段合并，值的顺序保留。"""
        order, merged = [], {}
        for c in reqs:
            f = c["field"]
            if f not in merged:
                merged[f] = {"field": f, "kind": c["kind"], "values": []}
                order.append(f)
            for v in c["values"]:
                if v not in merged[f]["values"]:
                    merged[f]["values"].append(v)
        return [merged[f] for f in order]

    def render(self, conds, game, depth=0, seen_dialog=None, indent="  "):
        seen_dialog = seen_dialog if seen_dialog is not None else set()
        out = []
        for c in conds:
            f, vals = c["field"], c["values"]

            if f in ("RequiredTextLines", "RequiredAnyTextLines", "RequiredQueuedTextLines"):
                label = {"RequiredTextLines": "必须听过这些对话",
                         "RequiredAnyTextLines": "下列对话听过任意一条即可",
                         "RequiredQueuedTextLines": "相关对话已进入队列"}[f]
                out.append(f"{indent}▸ {label}：")
                for v in vals:
                    if v in seen_dialog:
                        continue
                    seen_dialog.add(v)
                    info = self.graph.get(game, {}).get("dialogs", {}).get(v)
                    name = self.title_of(v) or v
                    npc = self.npc_cn((info or {}).get("npc", ""))
                    who = f"找 {npc} 交谈" if npc else "触发对话"
                    out.append(f"{indent}   · 「{name}」（{who}）")
                    if info and info.get("requires") and depth < 2:
                        out.append(f"{indent}     触发这句本身还需要：")
                        out.extend(self.render(info["requires"], game, depth + 1,
                                               seen_dialog, indent + "     "))

            elif f == "RequiredFalseTextLines":
                out.append(f"{indent}▸ 以下对话必须【还没看过】（否则这句不会出现）：")
                for v in vals:
                    out.append(f"{indent}   · {self.title_of(v) or v}")

            elif f == "RequiredSeenRooms":
                out.append(f"{indent}▸ 必须已经去过：")
                for v in vals:
                    out.append(f"{indent}   · {ROOM_NAMES.get(v, v)}")

            elif f == "RequiredCosmetics":
                out.append(f"{indent}▸ 必须已在承包商处购买：")
                for v in vals:
                    out.append(f"{indent}   · {COSMETIC_NAMES.get(v, self.title_of(v) or v)}")

            elif f == "RequiredScreenViewed":
                out.append(f"{indent}▸ 必须打开过：")
                for v in vals:
                    out.append(f"{indent}   · {SCREEN_NAMES.get(v, v)}")

            elif f == "RequiredMinUnlockedWeaponEnchantments":
                out.append(f"{indent}▸ 已解锁的武器形态（Aspect）总数 ≥ {vals[0]} 个（任何武器都算）")

            elif f in ("RequiredMinCompletedRuns", "RequiredMinRunsCleared"):
                out.append(f"{indent}▸ 至少通关 {vals[0]} 次")

            elif f == "RequiredMinNPCInteractions":
                out.append(f"{indent}▸ 与该 NPC 互动次数 ≥ {vals[0]}")

            elif f == "RequiredMinElapsedTime":
                out.append(f"{indent}▸ 游戏内时长达到 {vals[0]}（该对话的冷却/间隔限制）")

            elif f == "RequiredTrueFlags":
                out.append(f"{indent}▸ 需要满足：")
                for v in vals:
                    out.append(f"{indent}   · {FLAG_NAMES.get(v, v)}")

            elif f == "RequiredWeapon":
                out.append(f"{indent}▸ 需要装备：{WEAPON_CN.get(vals[0], vals[0])}")

            elif f == "RequiredTrait":
                out.append(f"{indent}▸ 需要已获得天赋：")
                for v in vals:
                    out.append(f"{indent}   · {self.title_of(v) or v}")

            else:
                out.append(f"{indent}▸ {f}: {', '.join(str(v) for v in vals)}")
        return out

    # ---------- 主 ----------
    def build(self, query, game="hades1"):
        a = self.find_aspect(query, game)
        if not a:
            return None
        aid = a["id"]
        title = self.title_of(aid) or aid
        desc = self.clean(self.text_of(aid + "Aspect") or "")

        weapon = a.get("weapon")
        same = [x for x in self.graph[game]["aspects"] if x.get("weapon") == weapon]
        idx = same.index(a) + 1 if a in same else "?"

        out = [f"【{title}】"]
        if desc:
            out.append(desc)
        out.append(f"{WEAPON_CN.get(weapon, weapon)} 的第 {idx} 个形态（Aspect）")

        reqs = self.merge_conditions(a.get("requires") or [])
        if not reqs:
            out.append("")
            out.append("这个形态没有额外解锁条件（基础形态，直接用）。")
            return "\n".join(out)

        out.append("")
        out.append("【解锁条件】（源码 GameStateRequirements 展开）")
        out.extend(self.render(reqs, game))

        out.append("")
        out.append("【出处】")
        out.append(f"  · {a.get('source')}")
        for c in reqs:
            if c["field"] in ("RequiredTextLines", "RequiredAnyTextLines"):
                for v in c["values"]:
                    info = self.graph.get(game, {}).get("dialogs", {}).get(v)
                    if info:
                        out.append(f"  · {info['source']}（{v}）")
                        break
        return "\n".join(out)

    def list_aspects(self, game="hades1"):
        rows = []
        for a in self.graph.get(game, {}).get("aspects", []):
            if a.get("has_requirements"):
                rows.append((a["id"], self.title_of(a["id"]) or a["id"]))
        return rows


def main():
    q = sys.argv[1] if len(sys.argv) > 1 else "SpearSpinTravel"
    r = Recipe()
    res = r.build(q)
    print(res if res else f"没找到「{q}」")
    print()
    print("=" * 40)
    print("有解锁条件的形态：")
    for i, t in r.list_aspects():
        print(f"  {t}  ({i})")


if __name__ == "__main__":
    main()
