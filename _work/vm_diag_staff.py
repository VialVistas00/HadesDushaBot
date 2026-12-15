import os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = r"D:\hades-kb\raw\hades2\Scripts"
p = os.path.join(d, "WeaponData_Staff.lua")
print("文件:", p, os.path.exists(p))
t = open(p, encoding="utf-8", errors="ignore").read()
print("行数:", len(t.splitlines()))
print("=== 前 30 行 ===")
for i, l in enumerate(t.splitlines()[:30], 1):
    print("%4d| %s" % (i, l[:130]))
print()
print("=== 顶层 Table 名（形如 Xxx = / Xxx = {）===")
names = re.findall(r"^\t*([A-Z][A-Za-z0-9_]+)\s*=\s*$", t, re.M)[:20]
print(names)
