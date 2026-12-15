# -*- coding: utf-8 -*-
"""把 gen_recipes.py 的条件展开深度从 2 层提到 3 层。

背景：render_list 的 max_depth=2 导致「某个条件本身怎么达成」只有两层，
      玩家看到「需要先解锁X」却不知道 X 怎么来。

同时加两个保护：
  1. 已有 seen 集合去环（原本就有，保留）
  2. flatten 输出总行数上限 120 行（避免极端条目撑爆）
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "gen_recipes.py")
src = open(P, encoding="utf-8").read()

# 1) max_depth 默认值 2 -> 3
old1 = "    def render_list(self, conds, depth=0, seen=None, max_depth=2):"
new1 = "    def render_list(self, conds, depth=0, seen=None, max_depth=3):"
if old1 in src:
    src = src.replace(old1, new1, 1)
    print("[OK] max_depth 2 -> 3")
else:
    print("[!] render_list 签名未匹配")

# 2) flatten 加行数上限
old2 = '''    def flatten(self, steps, depth=0):
        out = []
        pad = "  " * depth
        for s in steps:
            out.append(f"{pad}▸ {s['text']}")
            if s.get("sub_label"):
                out.append(f"{pad}   （{s['sub_label']}）")
            for item in s.get("sub", []):
                out.append(f"{pad}   · {item['line']}")
                if item.get("sub"):
                    out.extend(self.flatten(item["sub"], depth + 2))
        return out
'''

new2 = '''    MAX_FLAT_LINES = 120

    def flatten(self, steps, depth=0):
        out = []
        pad = "  " * depth
        for s in steps:
            if len(out) >= self.MAX_FLAT_LINES:
                out.append(f"{pad}▸ ……（条件链过长，其余略；完整原文见下方出处）")
                break
            out.append(f"{pad}▸ {s['text']}")
            if s.get("sub_label"):
                out.append(f"{pad}   （{s['sub_label']}）")
            for item in s.get("sub", []):
                if len(out) >= self.MAX_FLAT_LINES:
                    break
                out.append(f"{pad}   · {item['line']}")
                if item.get("sub"):
                    sub = self.flatten(item["sub"], depth + 2)
                    room = self.MAX_FLAT_LINES - len(out)
                    out.extend(sub[:max(0, room)])
        return out
'''

if old2 in src:
    src = src.replace(old2, new2, 1)
    print("[OK] flatten 加行数上限")
else:
    print("[!] flatten 未匹配")

bak = P + ".bak-depth-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print(f"[OK] 已写回，备份 {os.path.basename(bak)}")
