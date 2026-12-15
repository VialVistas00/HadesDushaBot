#!/bin/bash
# 修依赖版本冲突：transformers 5.x 在 integrations/accelerate.py 里有个 NameError
set -u
VENV="$HOME/.venv-hades"
LOG="$HOME/hades_fix.log"
echo "=== fix $(date) ===" > "$LOG"

"$VENV/bin/python" -m pip install -q --force-reinstall --no-deps \
    transformers==4.44.2 peft==0.13.2 accelerate==0.34.2 bitsandbytes==0.43.3 \
    -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1
echo "install rc=$?" >> "$LOG"

# 装回它们需要的依赖
"$VENV/bin/python" -m pip install -q \
    tokenizers==0.19.1 safetensors sentencepiece protobuf datasets==2.21.0 \
    -i https://mirrors.zju.edu.cn/pypi/web/simple >> "$LOG" 2>&1
echo "deps rc=$?" >> "$LOG"

"$VENV/bin/python" - <<'PY' >> "$LOG" 2>&1
import torch, transformers, peft, accelerate, bitsandbytes, datasets
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("transformers", transformers.__version__)
print("peft", peft.__version__)
print("accelerate", accelerate.__version__)
print("bitsandbytes", bitsandbytes.__version__)
print("datasets", datasets.__version__)
if torch.cuda.is_available():
    p = torch.cuda.get_device_properties(0)
    print("gpu", p.name, round(p.total_memory / 2**30, 1), "GB")
from transformers import AutoTokenizer
print("AutoTokenizer import OK")
from peft import LoraConfig
print("LoraConfig import OK")
PY
echo "FIXED" >> "$LOG"
