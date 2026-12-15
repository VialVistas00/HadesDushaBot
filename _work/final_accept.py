# -*- coding: utf-8 -*-
"""最终验收：
1) 模拟 MCP hades_recipe 工具的完整输出（用户实际看到的东西）
2) 确认运行中的 MCP 进程是本次代码修改之后启动的（否则缓存还是旧的）
"""
import sys, io, os, subprocess, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import hades_kb_mcp as M

FAIL = []

print("=" * 82)
print("一、MCP hades_recipe 完整输出（用户实际看到的）")
print("=" * 82)
CASES = [
    ("盾2", ["卡俄斯", "【解锁方式", "奔牛冲撞"]),
    ("盾3", ["宙斯", "【解锁方式", "风暴之盾"]),
    ("矛的第四形态", ["关羽", "冷艳锯", "【解锁方式"]),
    ("盾 4", ["贝奥武夫", "奈格灵之盾"]),
    ("涅墨西斯", ["剑2", "涅墨西斯"]),
    ("混沌之盾", ["盾2 = 卡俄斯形态", "盾3 = 宙斯形态"]),
]
for q, must in CASES:
    out = M.tool_recipe({"query": q}) or ""
    miss = [x for x in must if x not in out]
    ok = not miss and "没有找到" not in out
    print("  %s %-14s 长度=%-5d %s" % ("OK " if ok else "FAIL", q, len(out),
                                      "" if ok else "缺:%s" % miss))
    if not ok:
        FAIL.append((q, miss))
    if q in ("盾2", "矛的第四形态"):
        print("  " + "-" * 74)
        for ln in out.split("\n"):
            print("  | " + ln)
        print("  " + "-" * 74)

print()
print("=" * 82)
print("二、进程 / 文件时间线（确认 MCP 进程加载的是新代码）")
print("=" * 82)
code_mtime = os.path.getmtime(r"D:\hades-kb\tools\recipe_lookup.py")
lib_mtime = os.path.getmtime(r"D:\hades-kb\index\recipe_lib.json")
print("  recipe_lookup.py 修改:", datetime.datetime.fromtimestamp(code_mtime).strftime("%H:%M:%S"))
print("  recipe_lib.json  修改:", datetime.datetime.fromtimestamp(lib_mtime).strftime("%H:%M:%S"))

cmd = ["powershell", "-NoProfile", "-Command",
       'Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "hades_kb_mcp" } '
       '| ForEach-Object { $_.ProcessId.ToString() + "|" + $_.CreationDate.ToString("yyyy-MM-dd HH:mm:ss") }']
p = subprocess.run(cmd, capture_output=True)
s = p.stdout.decode("gbk", errors="replace").strip()
print("  MCP 进程:", s if s else "(未找到)")

for line in s.split("\n"):
    line = line.strip()
    if not line or "|" not in line:
        continue
    pid, ts = line.split("|", 1)
    try:
        t = datetime.datetime.strptime(ts.strip(), "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception:
        continue
    ok = t > code_mtime and t > lib_mtime
    print("  %s pid=%s 启动 %s 晚于代码与库修改" % ("OK " if ok else "FAIL", pid, ts))
    if not ok:
        FAIL.append(("进程 %s 早于修改" % pid, []))

print()
print("=" * 82)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for q, m in FAIL:
    print("  -", q, m)
print("=" * 82)
sys.exit(0 if not FAIL else 1)
