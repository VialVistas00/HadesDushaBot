#!/bin/bash
# 在超算上装训练环境。用独立 venv，不碰系统 python。
set -u
VENV="$HOME/.venv-hades"
LOG="$HOME/hades_setup.log"

echo "=== start $(date) ===" > "$LOG"

echo "[1/4] 建 venv" >> "$LOG"
rm -rf "$VENV"
python3 -m venv "$VENV" >> "$LOG" 2>&1 || {
    echo "venv 失败，尝试 without-pip" >> "$LOG"
    python3 -m venv --without-pip "$VENV" >> "$LOG" 2>&1
    curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py >> "$LOG" 2>&1
    "$VENV/bin/python" /tmp/get-pip.py >> "$LOG" 2>&1
}
"$VENV/bin/python" -m pip --version >> "$LOG" 2>&1 || { echo "PIP FAILED" >> "$LOG"; exit 1; }

echo "[2/4] 升级 pip（浙大镜像）" >> "$LOG"
"$VENV/bin/python" -m pip install -q --upgrade pip \
    -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1

echo "[3/4] 装 torch cu121（官方源）" >> "$LOG"
"$VENV/bin/python" -m pip install torch \
    --index-url https://download.pytorch.org/whl/cu121 >> "$LOG" 2>&1
echo "torch rc=$?" >> "$LOG"

echo "[4/4] 装训练依赖（浙大镜像）" >> "$LOG"
"$VENV/bin/python" -m pip install transformers peft datasets accelerate \
    bitsandbytes sentencepiece protobuf \
    -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1
echo "deps rc=$?" >> "$LOG"

echo "--- 版本确认 ---" >> "$LOG"
"$VENV/bin/python" - <<'PY' >> "$LOG" 2>&1
import torch, transformers, peft, bitsandbytes
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("transformers", transformers.__version__)
print("peft", peft.__version__)
print("bitsandbytes", bitsandbytes.__version__)
if torch.cuda.is_available():
    print("gpu", torch.cuda.get_device_name(0),
          round(torch.cuda.get_device_properties(0).total_memory/2**30, 1), "GB")
PY

echo "=== done $(date) ===" >> "$LOG"
echo READY >> "$LOG"
