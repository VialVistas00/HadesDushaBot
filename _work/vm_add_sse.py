# -*- coding: utf-8 -*-
"""给推理服务补上 SSE 流式响应——DSH 用 stream:true，返回普通 JSON 会被判为流断。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


SVC = r'''# -*- coding: utf-8 -*-
"""杜莎本地推理服务（CPU / transformers + PEFT），OpenAI 兼容，支持 SSE 流式。"""
import json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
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


def flatten_content(c):
    if c is None:
        return ""
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        out = []
        for p in c:
            if isinstance(p, str):
                out.append(p)
            elif isinstance(p, dict):
                out.append(p.get("text") or p.get("content") or "")
        return "".join(out)
    return str(c)


def normalize(messages):
    out = []
    for m in messages:
        role = (m.get("role") or "user").lower()
        text = flatten_content(m.get("content"))
        if role == "tool":
            if text:
                out.append({"role": "user", "content": "[工具返回] " + text})
            continue
        if role not in ("system", "user", "assistant"):
            role = "user"
        if role == "assistant":
            tc = m.get("tool_calls")
            if tc and not text:
                try:
                    text = "[调用工具] " + json.dumps(tc, ensure_ascii=False)[:300]
                except Exception:
                    text = "[调用工具]"
        if not text:
            continue
        out.append({"role": role, "content": text})
    if not out:
        out = [{"role": "user", "content": "你好"}]
    if out[0]["role"] == "assistant":
        out.insert(0, {"role": "user", "content": "你好"})
    # DSH 会把整个历史全发过来（实测 16 万 token），只留 system + 最近 4 条
    sys_msgs = [m for m in out if m["role"] == "system"][:1]
    rest = [m for m in out if m["role"] != "system"][-4:]
    out = sys_msgs + rest
    for m in out:
        if len(m["content"]) > 2000:
            m["content"] = m["content"][:2000] + "…"
    return out


def generate(messages, max_tokens, temperature):
    msgs = normalize(messages)
    if not any(m["role"] == "system" for m in msgs):
        msgs = [{"role": "system", "content": PERSONA}] + msgs
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    if ids["input_ids"].shape[1] > 1500:
        ids["input_ids"] = ids["input_ids"][:, -1500:]
        ids["attention_mask"] = ids["attention_mask"][:, -1500:]
    with torch.no_grad():
        out = model.generate(
            **ids, max_new_tokens=min(max_tokens, 400),
            do_sample=temperature > 0.05,
            temperature=max(temperature, 0.05), top_p=0.9,
            repetition_penalty=1.05, pad_token_id=tok.eos_token_id)
    n = out.shape[1] - ids["input_ids"].shape[1]
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    return ans, int(n)


app = FastAPI()


class ChatReq(BaseModel):
    model: str = "hades-dusa"
    messages: list
    max_tokens: int = 320
    temperature: float = 0.7
    stream: bool = False


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "hades-dusa", "object": "model"}]}


@app.get("/health")
def health():
    return {"ok": True, "backend": "cpu-bf16"}


def sse_chunk(cid, model_name, delta, finish=None):
    d = {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()),
         "model": model_name,
         "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return "data: " + json.dumps(d, ensure_ascii=False) + "\n\n"


@app.post("/v1/chat/completions")
def chat(req: ChatReq):
    cid = "chatcmpl-hades-%d" % int(time.time() * 1000)
    try:
        ans, n = generate(req.messages, req.max_tokens, req.temperature)
    except Exception as e:
        import traceback
        traceback.print_exc()
        ans, n = "呃……我这边出了点岔子，殿下。", 0

    if req.stream:
        # DSH 走的是流式，必须按 SSE 返回，否则它会报 "Stream ended without finish_reason"
        def gen():
            yield sse_chunk(cid, req.model, {"role": "assistant", "content": ""})
            # 按小块发，避免单条太长
            step = 32
            for i in range(0, len(ans), step):
                yield sse_chunk(cid, req.model, {"content": ans[i:i + step]})
            yield sse_chunk(cid, req.model, {}, "stop")
            yield "data: [DONE]\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")

    return {
        "id": cid, "object": "chat.completion", "model": req.model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": ans},
                     "finish_reason": "stop"}],
        "usage": {"completion_tokens": n},
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
'''

sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(SVC.encode('utf-8'))
sftp.close()
print('服务脚本已更新（支持 SSE 流式）')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

for i in range(15):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    print('  [%3ds] %s' % ((i + 1) * 10, r[:60] or '(还没起)'))
    if '"ok"' in r:
        break

print('\n=== 流式自测 ===')
print(run('curl -s --max-time 120 -N -X POST http://127.0.0.1:8090/v1/chat/completions '
          '-H "Content-Type: application/json" -H "Authorization: Bearer sk-local" '
          '-d "{\\"messages\\":[{\\"role\\":\\"user\\",\\"content\\":\\"你叫什么\\"}],\\"max_tokens\\":40,\\"stream\\":true}" 2>&1', t=180)[:900])
c.close()
