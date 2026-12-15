#!/bin/bash
# 预下载 Qwen2.5-7B-Instruct 到本地缓存（走 hf-mirror）
set -u
export HF_ENDPOINT=https://hf-mirror.com
export HF_HUB_ENABLE_HF_TRANSFER=0
LOG="$HOME/hades_dl.log"
VENV="$HOME/.venv-hades"

echo "=== start $(date) ===" > "$LOG"
"$VENV/bin/python" -m pip install -q huggingface_hub -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1

"$VENV/bin/python" - <<'PY' >> "$LOG" 2>&1
import os, time
from huggingface_hub import snapshot_download
t = time.time()
p = snapshot_download(
    "Qwen/Qwen2.5-7B-Instruct",
    allow_patterns=["*.json", "*.safetensors", "*.model", "tokenizer*", "vocab*", "merges*"],
    max_workers=4,
)
print("DONE", p, round(time.time() - t), "s")
PY

echo "--- 缓存大小 ---" >> "$LOG"
du -sh "$HOME/.cache/huggingface/hub" 2>/dev/null >> "$LOG"
echo "READY" >> "$LOG"
