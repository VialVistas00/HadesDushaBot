#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades / Hades II 知识库构建器
只采集"逻辑层"内容：脚本(Lua)、数据表(SJSON)、对话/字幕/文本、数据驱动描述、声明式配置。
排除全部美术与音频：Bink 视频、纹理包(.pkg)、字体位图、动画骨架(.sdb/.gpk)、音源(.bank/.fsb)、
着色器、地图二进制(.thing_bin)、.sga 帧数据等。

产出:
  raw/hades1/...        Hades I 原始源码 + 数据（仅文本/逻辑）
  raw/hades2/...        Hades II 原始源码 + 数据
  index/inventory.json  文件清单（类别/大小/sha1）
  index/stats.json      统计
"""
import os, sys, json, shutil, hashlib, re
from pathlib import Path
from collections import Counter, defaultdict

SRC = {
    "hades1": Path(r"D:\Steam\steamapps\common\Hades\Content"),
    "hades2": Path(r"D:\Steam\steamapps\common\Hades II\Content"),
}
KB = Path(r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
RAW = KB / "raw"
IDX = KB / "index"

# ---------------------------------------------------------------- 分类规则
# (glob 或 目录前缀) -> (类别, 是否收录)
# 类别: script / data / text / meta / art(排除) / audio(排除)
DIR_RULES = {
    # ---------- Hades I ----------
    ("hades1", "Scripts"):                         ("script", True),
    ("hades1", "Game/Text"):                       ("text",   True),
    ("hades1", "Subtitles"):                       ("text",   True),
    ("hades1", "Maps"):                            ("data",   True),
    ("hades1", "Mods"):                            ("meta",   True),
    ("hades1", "Game"):                            ("data",   True),
    ("hades1", "Movies"):                          ("art",    False),
    ("hades1", "Win/Packages"):                    ("art",    False),
    ("hades1", "Win/Fonts"):                       ("art",    False),
    ("hades1", "Win/EffectsForgeD3D11"):           ("art",    False),
    ("hades1", "Win/EffectsForgeVulkan"):          ("art",    False),
    ("hades1", "Win/Maps"):                        ("data",   True),
    ("hades1", "Audio"):                           ("audio",  False),
    # ---------- Hades II ----------
    ("hades2", "Scripts"):                         ("script", True),
    ("hades2", "Game/Text"):                       ("text",   True),
    ("hades2", "Game"):                            ("data",   True),
    ("hades2", "Maps"):                            ("data",   True),
    ("hades2", "Audio"):                           ("audio",  False),
    ("hades2", "Movies"):                          ("art",    False),
    ("hades2", "Packages"):                        ("art",    False),
    ("hades2", "Fonts"):                           ("art",    False),
    ("hades2", "GR2"):                             ("art",    False),
    ("hades2", "Shaders"):                         ("art",    False),
}

# 扩展名兜底规则（目录规则没命中时）
EXT_RULES = {
    ".lua":  ("script", True),
    ".sjson":("data",   True),
    ".json": ("data",   True),
    ".txt":  ("meta",   True),
    ".md":   ("meta",   True),
    ".csv":  ("text",   True),
    ".map_text": ("data", True),
    # 明确排除
    ".bik":  ("art",   False),
    ".bik_atlas": ("art", False),
    ".pkg":  ("art",   False),
    ".pkg_manifest": ("art", False),
    ".xnb":  ("art",   False),
    ".remap":("art",   False),
    ".thing_bin": ("art", False),
    ".sga":  ("art",   False),
    ".sdb":  ("art",   False),
    ".gpk":  ("art",   False),
    ".lz4":  ("art",   False),
    ".shader": ("art", False),
    ".frag": ("art",   False),
    ".vert": ("art",   False),
    ".bank": ("audio", False),
    ".fsb":  ("audio", False),
    ".ttf":  ("art",   False),
    ".otf":  ("art",   False),
    ".dll":  ("art",   False),
    ".cur":  ("art",   False),
    ".ico":  ("art",   False),
}

# 目录级排除：动画定义只描述美术帧，不收录；但其中的数值/事件并非权威回答来源
EXCLUDE_SUBPATHS = {
    ("hades1", "Game/Animations"),
    ("hades2", "Game/Animations"),
    ("hades1", "Win"),
    ("hades2", "GR2"),
}
INCLUDE_OVERRIDE = {
    ("hades1", "Win/Maps"),
}


def classify(game: str, rel: Path):
    relposix = rel.as_posix()
    # 目录规则：最长前缀优先
    best = None
    for (g, prefix), rule in DIR_RULES.items():
        if g != game:
            continue
        if relposix == prefix or relposix.startswith(prefix + "/"):
            if best is None or len(prefix) > len(best[0]):
                best = (prefix, rule)
    cat, keep = (best[1] if best else (None, None))
    if cat is None:
        cat, keep = EXT_RULES.get(rel.suffix.lower(), ("data", True))
    # 目录级覆盖排除
    for (g, sub) in EXCLUDE_SUBPATHS:
        if g == game and (relposix == sub or relposix.startswith(sub + "/")):
            if (g, sub) not in INCLUDE_OVERRIDE:
                keep = False
                cat = "art"
    # 子路径名字里带 VFX / Anim 的 SJSON 一律排除（美术/特效描述）
    if keep and rel.suffix.lower() == ".sjson":
        parts = [p.lower() for p in rel.parts]
        if any(k in p for p in parts for k in ("vfx", "anim", "bloom", "colorgrading", "prefabs", "gui")):
            keep = False
            cat = "art"
    return cat, keep


def sha1(path: Path, limit=None) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    inventory = []
    stats = defaultdict(lambda: {"files": 0, "bytes": 0})
    excluded = []
    for game, src in SRC.items():
        if not src.exists():
            print(f"[WARN] missing source: {src}")
            continue
        for path in src.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(src)
            cat, keep = classify(game, rel)
            key = f"{game}/{cat}"
            if not keep:
                excluded.append({"game": game, "path": rel.as_posix(),
                                 "category": cat, "bytes": path.stat().st_size})
                stats[f"{game}/EXCLUDED"]["files"] += 1
                stats[f"{game}/EXCLUDED"]["bytes"] += path.stat().st_size
                continue
            dest = RAW / game / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
            size = path.stat().st_size
            inventory.append({
                "game": game,
                "path": rel.as_posix(),
                "category": cat,
                "bytes": size,
                "sha1": sha1(path),
            })
            stats[key]["files"] += 1
            stats[key]["bytes"] += size
            print(f"  + [{cat}] {game}/{rel.as_posix()}")

    IDX.mkdir(parents=True, exist_ok=True)
    (IDX / "inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=1), encoding="utf-8")
    (IDX / "excluded.json").write_text(
        json.dumps(excluded, ensure_ascii=False, indent=1), encoding="utf-8")
    (IDX / "stats.json").write_text(
        json.dumps({k: {"files": v["files"],
                        "MB": round(v["bytes"] / 1048576, 2)} for k, v in sorted(stats.items())},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(i["bytes"] for i in inventory)
    print(f"\n[OK] 收录 {len(inventory)} 个文件, {total/1048576:.1f} MB")
    print(f"[OK] 排除 {len(excluded)} 个美术/音频文件")
    print(json.dumps({k: {"files": v["files"], "MB": round(v["bytes"]/1048576, 2)}
                      for k, v in sorted(stats.items())}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
