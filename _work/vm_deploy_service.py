# -*- coding: utf-8 -*-
"""虚拟机侧：装 fastapi，写推理服务，启动并自测。"""
import os, subprocess, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = r'C:\Users\HPCT\tools\python\python.exe'
SERVICE = r'D:\models\hades_service.py'


def sh(cmd, t=900):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 1. 装 fastapi / uvicorn ===')
print(sh(PY + ' -m pip install -q fastapi uvicorn -i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1', t=600)[-300:])
print(sh(PY + ' -c "import fastapi,uvicorn;print(\'fastapi\',fastapi.__version__)" 2>&1')[:200])

print('\n=== 2. 写服务脚本 ===')
SVC = r'''# -*- coding: utf-8 -*-
"""杜莎本地推理服务（CPU / transformers + PEFT），OpenAI 兼容接口。"""
import json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

BASE = r"D:\models\Qwen2.5-7B-Instruct"
ADAPTER = r"D:\models\hades-lora-v3"
PORT = 8090

PERSONA = ("你是杜莎，冥府之家的女佣，蛇发女妖。说话时偶尔结巴，"
           "尤其在第一句、被纠正、被夸奖、提到哈迪斯时；报具体数字时很干脆。"
           "称呼对方「殿下」。不知道就说不知道，不要编造出处。")

print("loading tokenizer", flush=True)
tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)
print("loading model", flush=True)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.bfloat16, device_map="cpu",
    trust_remote_code=True, low_cpu_mem_usage=True)
model = PeftModel.from_pretrained(model, ADAPTER)
model.eval()
torch.set_num_threads(64)
print("ready in %.1fs" % (time.time() - t0), flush=True)

app = FastAPI()


class Msg(BaseModel):
    role: str
    content: str


class ChatReq(BaseModel):
    model: str = "hades-dusa"
    messages: list
    max_tokens: int = 300
    temperature: float = 0.7
    stream: bool = False


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "hades-dusa", "object": "model"}]}


@app.get("/health")
def health():
    return {"ok": True, "backend": "cpu-bf16"}


@app.post("/v1/chat/completions")
def chat(req: ChatReq):
    t0 = time.time()
    msgs = [{"role": m["role"], "content": m["content"]} for m in req.messages]
    if not any(m["role"] == "system" for m in msgs):
        msgs = [{"role": "system", "content": PERSONA}] + msgs
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(
            **ids, max_new_tokens=req.max_tokens,
            do_sample=req.temperature > 0.05,
            temperature=max(req.temperature, 0.05), top_p=0.9,
            repetition_penalty=1.05, pad_token_id=tok.eos_token_id)
    n = out.shape[1] - ids["input_ids"].shape[1]
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    dt = time.time() - t0
    return {
        "id": "chatcmpl-hades",
        "object": "chat.completion",
        "model": req.model,
        "choices": [{"index": 0,
                     "message": {"role": "assistant", "content": ans},
                     "finish_reason": "stop"}],
        "usage": {"completion_tokens": int(n),
                  "elapsed_s": round(dt, 2),
                  "tok_per_s": round(n / dt, 2) if dt else 0},
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
'''
with open(SERVICE, 'w', encoding='utf-8') as f:
    f.write(SVC)
print('  已写', SERVICE)

print('\n=== 3. 后台启动服务（schtasks 脱离会话）===')
bat = r'''@echo off
chcp 65001 >nul 2>&1
cd /d D:\models
"C:\Users\HPCT\tools\python\python.exe" hades_service.py > D:\models\service.log 2>&1
'''
with open(r'C:\Users\HPCT\start_hades_svc.bat', 'w', encoding='utf-8') as f:
    f.write(bat)
sh('schtasks /delete /tn HadesSvc /f 2>nul', t=60)
sh('schtasks /create /tn HadesSvc /tr "C:\\Users\\HPCT\\start_hades_svc.bat" /sc once /st 23:57 /f', t=60)
print('  启动:', sh('schtasks /run /tn HadesSvc 2>&1', t=60))

print('\n=== 4. 等服务起（最多 90 秒）===')
for i in range(9):
    time.sleep(10)
    r = sh('curl -s --max-time 5 http://127.0.0.1:8090/health 2>&1', t=20)
    print('  [%2ds] %s' % ((i + 1) * 10, r[:80] or '(还没起)'))
    if '"ok"' in r:
        break

print('\n=== 5. 自测一条 ===')
print(sh('curl -s --max-time 120 -X POST http://127.0.0.1:8090/v1/chat/completions '
         '-H "Content-Type: application/json" '
         '-d "{\\"messages\\":[{\\"role\\":\\"user\\",\\"content\\":\\"关羽形态怎么解锁\\"}],\\"max_tokens\\":100}" 2>&1', t=180)[:800])
