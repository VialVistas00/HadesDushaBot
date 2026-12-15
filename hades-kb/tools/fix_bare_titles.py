# -*- coding: utf-8 -*-
"""把裸 ID 标题（如 BaseStaffAspect2）转成可读中文标题。

规律（从 WeaponShopData.lua 实测）：
  XxxAspectN  = 该形态的第 N 级强化（N=2..5），TraitUpgrade 指向基础形态 XxxAspect
所以标题应该是「<基础形态中文名> 强化 N 级」。

其余裸 ID（赏金 / 成就 / 虚空之镜升级 / 使魔）同样从中文文本里找 DisplayName。
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

# ── 建立 Id -> DisplayName 索引（扫两作所有 zh-CN sjson）────────────────────
def build_dn_index():
    idx = {}
    for txt_dir in (TXT1, TXT2):
        if not os.path.isdir(txt_dir):
            continue
        for fn in os.listdir(txt_dir):
            if not fn.endswith(".sjson"):
                continue
            p = os.path.join(txt_dir, fn)
            try:
                c = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            # 按 { ... Id = "X" ... DisplayName = "Y" ... } 逐块解析
            for m in re.finditer(
                r'Id\s*=\s*"([^"]+)"((?:(?!\n\s*\{)[\s\S]){0,1500}?)DisplayName\s*=\s*"([^"]+)"',
                c,
            ):
                rid, dn = m.group(1), m.group(3)
                # 跳过带格式占位符的
                if "{" in dn and "$" in dn:
                    continue
                if rid not in idx:
                    idx[rid] = dn
    return idx


DN = build_dn_index()


def title_for(raw: str, kind: str):
    """把一个裸 ID 转成可读标题，转不了返回 None。"""
    # 1) 形态强化：XxxAspect2 -> 基础形态 + N 级
    m = re.match(r'^(\w+?Aspect)(\d)$', raw)
    if m:
        base, num = m.group(1), int(m.group(2))
        base_dn = DN.get(base)
        if base_dn:
            return f"{base_dn} 强化 {num} 级"
        return f"{base} 强化 {num} 级"

    # 2) 直接查 DisplayName
    dn = DN.get(raw)
    if dn and not re.fullmatch(r"[A-Za-z0-9_]+", dn):
        return dn

    return None


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    fixed = 0
    left = []

    for g in lib:
        for rid, r in lib[g].items():
            t = (r.get("title") or "").strip()
            if not re.fullmatch(r"[A-Za-z0-9_]+", t):
                continue
            new = title_for(t, r.get("kind"))
            if new:
                r["title"] = new
                # 把原 ID 保留成别名
                al = r.get("aliases") or []
                if t not in al:
                    al.append(t)
                r["aliases"] = al
                fixed += 1
            else:
                left.append((g, t, r.get("kind")))

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 裸 ID 标题修正 {fixed} 条")
    print(f"[!] 仍未解决 {len(left)} 条：")
    for g, t, k in left[:20]:
        print(f"    {g} | {k} | {t}")


if __name__ == "__main__":
    main()
