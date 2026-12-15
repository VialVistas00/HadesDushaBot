import io
import sys
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# 删除旧的错误 yarn 条目文件
p = r"D:\hades-kb\data\rarity_correct.json"
if os.path.exists(p):
    os.remove(p)
    print("removed:", os.path.basename(p))

# 把新文件送到 VM
print("done")
