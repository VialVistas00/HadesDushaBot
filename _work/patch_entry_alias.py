# -*- coding: utf-8 -*-
"""放宽 tool_entry 的 recipe 命中判定：id 相同 或 eid 精确出现在 aliases 里。
否则 tool_entry("WeaponTorchSpecial") 拿不到 h2_torch_special（两者 id 不同）。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
MCP = r"D:\hades-kb\tools\hades_kb_mcp.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

src = open(MCP, encoding="utf-8").read()
old = '''        if _r and _r.get("id") == eid and (_r.get("answer") or _r.get("description")):
            return _rl_fmt(_r)'''
new = '''        # 命中条件：条目 id 与 eid 相同，或 eid 精确出现在该条目的 aliases 里
        # （后者让 tool_entry("WeaponTorchSpecial") 也能拿到 h2_torch_special 这种人工条目）
        if _r:
            _same = _r.get("id") == eid
            _alias = eid in (_r.get("aliases") or [])
            if (_same or _alias) and (_r.get("answer") or _r.get("description")):
                return _rl_fmt(_r)'''

n = src.count(old)
print("匹配次数:", n)
if n != 1:
    print("[FAIL] 未唯一匹配")
    sys.exit(1)

src = src.replace(old, new)
try:
    compile(src, MCP, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL]", e)
    sys.exit(1)

bak = MCP + ".bak-aliasentry-" + TS
shutil.copy2(MCP, bak)
open(MCP, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak))
