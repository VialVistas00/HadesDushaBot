#!/bin/bash
# 下一个小模型（3B）先跑通训练流程，验证脚本正确性
set -u
VENV="$HOME/.venv-hades"
LOG="$HOME/hades_dl3.log"
echo "=== 3B dl $(date) ===" > "$LOG"

"$VENV/bin/python" - <<'PY' >> "$LOG" 2>&1
import time
from modelscope import snapshot_download
t = time.time()
p = snapshot_download("qwen/Qwen2.5-3B-Instruct",
                      local_dir="/home/cyp/models/Qwen2.5-3B-Instruct")
print("DONE", p, round(time.time() - t), "s")
PY
du -sh "$HOME/models/Qwen2.5-3B-Instruct" 2>/dev/null >> "$LOG"
echo "READY3B" >> "$LOG"
