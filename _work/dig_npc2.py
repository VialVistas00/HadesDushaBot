import os
import re
import base64

KB = r"D:\hades-kb"
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = []
p = os.path.join(TXT1, "_NPCData.zh-CN.sjson")
c = open(p, encoding="utf-8", errors="ignore").read()

# 找 NyxRevealsArthurAspect01 前后完整块（含中文）
i = c.find("NyxRevealsArthurAspect01")
if i >= 0:
    start = c.rfind("{", 0, i)
    # 往后找 1500 字符
    lines.append("=== NyxRevealsArthurAspect01 完整块（前 1800 字）===")
    lines.append(c[start: start + 1800])

lines.append("")
lines.append("=== 找中文台词的句式（DisplayName 里含中文）===")
# 统计：这个文件里 Event: 出现次数、DisplayName 含中文的次数
lines.append(f"  文件大小: {len(c)} 字符")
lines.append(f"  'Event:' 出现: {c.count('Event:')} 次")
cn = len(re.findall(r'DisplayName\s*=\s*"[^"]*[\u4e00-\u9fff]', c))
lines.append(f"  DisplayName 含中文: {cn} 次")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
