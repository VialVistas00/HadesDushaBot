# -*- coding: utf-8 -*-
"""01:00 轮次最终验收：路由修复 + 新条目 + 进程时间线。"""
import sys, io, os, subprocess, datetime
os.environ["HADES_KB_TOKEN"] = "vmdev"
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import hades_kb_mcp as M

FAIL = []
def chk(c, m):
    print(("  [OK] " if c else "  [FAIL] ") + m)
    if not c: FAIL.append(m)

print("=" * 82)
print("一、本轮核心修复：tool_entry 现在返回编号")
print("=" * 82)
out = M.tool_entry({"id": "ShieldRushBonusProjectileTrait", "game": "hades1"}) or ""
chk("盾2" in out and "卡俄斯" in out, "tool_entry(ShieldRushBonusProjectileTrait) -> 含「盾2」「卡俄斯」")
print("  " + "-" * 74)
for ln in out.split("\n")[:6]:
    print("  | " + ln)
print("  " + "-" * 74)
out2 = M.tool_entry({"id": "ShieldTwoShieldTrait", "game": "hades1"}) or ""
chk("盾3" in out2 and "宙斯" in out2, "tool_entry(ShieldTwoShieldTrait) -> 含「盾3」「宙斯」")

print()
print("=" * 82)
print("二、hades_recipe 新描述")
print("=" * 82)
d = M.TOOLS["hades_recipe"]["schema"]["description"]
chk("首选工具" in d and "数值" in d and "编号" in d, "描述含「首选工具 / 数值 / 编号」")

print()
print("=" * 82)
print("三、本轮新条目 h2_torch_special")
print("=" * 82)
out3 = M.tool_recipe({"query": "火炬特技吃攻速吗"}) or ""
chk("ChargeTime" in out3 and "0.925" in out3 and "Cooldown" in out3,
    "tool_recipe 返回蓄力/冷却对照 长度=%d" % len(out3))
print("  " + "-" * 74)
for ln in out3.split("\n")[:16]:
    print("  | " + ln)
print("  " + "-" * 74)

print()
print("=" * 82)
print("四、回归抽查")
print("=" * 82)
for q, must in [("杖1特攻", "Damage = 40"), ("双重祝福", "IsDuoBoon"),
                ("盾2", "卡俄斯"), ("强弓手", "450")]:
    o = M.tool_recipe({"query": q}) or ""
    chk(must in o, "%-10s -> %s" % (q, "完整" if must in o else "缺失"))

print()
print("=" * 82)
print("五、进程时间线")
print("=" * 82)
mcp_m = os.path.getmtime(r"D:\hades-kb\tools\hades_kb_mcp.py")
lib_m = os.path.getmtime(r"D:\hades-kb\index\recipe_lib.json")
for nm, t in [("hades_kb_mcp.py", mcp_m), ("recipe_lib.json", lib_m)]:
    print("  %-20s %s" % (nm, datetime.datetime.fromtimestamp(t).strftime("%H:%M:%S")))
cmd = ["powershell", "-NoProfile", "-Command",
       'Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "hades_kb_mcp" } '
       '| ForEach-Object { $_.ProcessId.ToString() + "|" + $_.CreationDate.ToString("yyyy-MM-dd HH:mm:ss") }']
p = subprocess.run(cmd, capture_output=True)
for line in p.stdout.decode("gbk", errors="replace").strip().split("\n"):
    line = line.strip()
    if not line or "|" not in line:
        continue
    pid, ts = line.split("|", 1)
    try:
        t = datetime.datetime.strptime(ts.strip(), "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception:
        continue
    ok = t > mcp_m and t > lib_m
    chk(ok, "pid=%s 启动 %s（晚于改动）" % (pid, ts.strip()))

print()
print("=" * 82)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for f in FAIL:
    print("  -", f)
print("=" * 82)
sys.exit(0 if not FAIL else 1)
