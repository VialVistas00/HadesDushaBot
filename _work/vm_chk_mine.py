import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"D:\hades-kb\tools\mine.py"
s = open(p, encoding="utf-8", errors="replace").read()
print("文件大小:", os.path.getsize(p))
print("含 _try_recipe:", "_try_recipe" in s)
print("含 UNLOCK_HINTS:", "UNLOCK_HINTS" in s)
print("含 【配方库】:", "【配方库】" in s)
print("含 name_hits:", "def name_hits" in s)
import re
for m in re.finditer(r"^def (\w+)", s, re.M):
    print("  def", m.group(1))
