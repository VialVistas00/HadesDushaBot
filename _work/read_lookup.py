import os
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "recipe_lookup.py")
txt = open(p, encoding="utf-8", errors="ignore").read()

lines = []
# 打印 lookup 函数完整实现，看在哪里插入别名
i = txt.find("def lookup(")
j = txt.find("\ndef ", i + 10)
lines.append("=== lookup() 完整实现 ===")
lines.append(txt[i:j] if j > i else txt[i:i+4000])

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
