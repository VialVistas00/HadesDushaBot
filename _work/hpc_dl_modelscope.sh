#!/bin/bash
# hf-mirror 只有 1.6MB/s，换 ModelScope 的国内 CDN
set -u
VENV="$HOME/.venv-hades"
LOG="$HOME/hades_dl2.log"
echo "=== modelscope dl $(date) ===" > "$LOG"

pkill -f "snapshot_download" 2>/dev/null
pkill -f "hpc_download.sh" 2>/dev/null
sleep 2

"$VENV/bin/python" -m pip install -q modelscope -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1
echo "modelscope rc=$?" >> "$LOG"

mkdir -p "$HOME/models"
"$VENV/bin/python" - <<'PY' >> "$LOG" 2>&1
import time
from modelscope import snapshot_download
t = time.time()
p = snapshot_download("qwen/Qwen2.5-7B-Instruct",
                      local_dir="/home/cyp/models/Qwen2.5-7B-Instruct")
print("DONE", p, round(time.time() - t), "s")
PY

echo "--- 大小 ---" >> "$LOG"
du -sh "$HOME/models/Qwen2.5-7B-Instruct" 2>/dev/null >> "$LOG"
ls -la "$HOME/models/Qwen2.5-7B-Instruct" 2>/dev/null | head -12 >> "$LOG"
echo "READY" >> "$LOG"
