# -*- coding: utf-8 -*-
"""22:00 轮次最终验收：MCP hades_recipe 实际输出 + 进程时间线。"""
import sys, io, os, subprocess, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import hades_kb_mcp as M

FAIL = []
print("=" * 82)
print("一、MCP hades_recipe 实际输出")
print("=" * 82)
CASES = [
    ("强弓手",        ["ShadeBowUnit", "450", "1.35", "查不到"]),
    ("形态界面怎么开",  ["六把武器", "泰坦之血", "AspectsUnlocked"]),
    ("爱神特攻",       ["1.8", "1.3", "RarityLevels"]),
    ("盾2",          ["卡俄斯", "【解锁方式"]),
    ("矛的第四形态",    ["关羽", "冷艳锯"]),
]
for q, must in CASES:
    out = M.tool_recipe({"query": q}) or ""
    miss = [x for x in must if x not in out]
    ok = not miss and "没有找到" not in out
    print("  %s %-14s 长度=%-5d %s" % ("OK " if ok else "FAIL", q, len(out),
                                      "" if ok else "缺:%s" % miss))
    if not ok:
        FAIL.append((q, miss))
    if q in ("强弓手", "形态界面怎么开"):
        print("  " + "-" * 74)
        for ln in out.split("\n")[:26]:
            print("  | " + ln)
        print("  " + "-" * 74)

print()
print("=" * 82)
print("二、进程时间线")
print("=" * 82)
code_m = os.path.getmtime(r"D:\hades-kb\tools\recipe_lookup.py")
lib_m = os.path.getmtime(r"D:\hades-kb\index\recipe_lib.json")
data_m = os.path.getmtime(r"D:\hades-kb\data\enemies_gap22.json")
for nm, t in [("recipe_lookup.py", code_m), ("recipe_lib.json", lib_m), ("enemies_gap22.json", data_m)]:
    print("  %-20s %s" % (nm, datetime.datetime.fromtimestamp(t).strftime("%H:%M:%S")))

cmd = ["powershell", "-NoProfile", "-Command",
       'Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "hades_kb_mcp" } '
       '| ForEach-Object { $_.ProcessId.ToString() + "|" + $_.CreationDate.ToString("yyyy-MM-dd HH:mm:ss") }']
p = subprocess.run(cmd, capture_output=True)
s = p.stdout.decode("gbk", errors="replace").strip()
for line in s.split("\n"):
    line = line.strip()
    if not line or "|" not in line:
        continue
    pid, ts = line.split("|", 1)
    try:
        t = datetime.datetime.strptime(ts.strip(), "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception:
        continue
    ok = t > code_m and t > lib_m
    print("  %s pid=%s 启动 %s" % ("OK " if ok else "FAIL", pid, ts.strip()))
    if not ok:
        FAIL.append(("进程 %s 早于修改" % pid, []))

print()
print("=" * 82)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for q, m in FAIL:
    print("  -", q, m)
print("=" * 82)
sys.exit(0 if not FAIL else 1)
