# -*- coding: utf-8 -*-
"""最终版推理服务：先用 mine 挖游戏源码，再让 7B 基于证据作答。

这样模型的职责从「记住知识」变成「读懂证据 + 用人话组织」，正好是它擅长的。
"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


SVC = r'''# -*- coding: utf-8 -*-
"""杜莎本地推理服务：mine 挖源码 + 7B 组织答案，OpenAI 兼容 + SSE 流式。"""
import json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KB_TOOLS = r"D:\hades-kb\tools"
sys.path.insert(0, KB_TOOLS)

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
           "称呼对方「殿下」。")

# ── 加载挖矿工具（纯本地函数，不起 HTTP）──
mine = None
try:
    import mine as _mine
    mine = _mine
    print("mine 已加载", flush=True)
except Exception as e:
    print("mine 加载失败:", e, flush=True)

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


def last_user(messages):
    """取最后一条 user 消息当检索 query。"""
    for m in reversed(messages or []):
        if (m.get("role") or "").lower() == "user":
            return flatten_content(m.get("content"))
    return ""


def normalize(messages):
    """保留 system + 最近 4 条；工具消息并入 user。"""
    out = []
    for m in messages:
        role = (m.get("role") or "user").lower()
        text = flatten_content(m.get("content"))
        if role == "tool":
            if text:
                out.append({"role": "user", "content": "[工具返回] " + text[:800]})
            continue
        if role not in ("system", "user", "assistant"):
            role = "user"
        if role == "assistant":
            tc = m.get("tool_calls")
            if tc and not text:
                try:
                    text = "[调用了工具] " + json.dumps(tc, ensure_ascii=False)[:200]
                except Exception:
                    text = "[调用了工具]"
        if not text:
            continue
        out.append({"role": role, "content": text})
    if not out:
        out = [{"role": "user", "content": "你好"}]
    sys_msgs = [m for m in out if m["role"] == "system"][:1]
    rest = [m for m in out if m["role"] != "system"][-4:]
    out = sys_msgs + rest
    for m in out:
        if len(m["content"]) > 1500:
            m["content"] = m["content"][:1500] + "…"
    return out


MINE_CACHE = {}


def dig(question):
    """挖游戏源码。返回证据文本（失败就空串，不影响主流程）。"""
    q = (question or "").strip()
    if not q or mine is None:
        return "", 0.0
    if q in MINE_CACHE:
        return MINE_CACHE[q]
    t0 = time.time()
    try:
        r = mine.mine(q, want_save=False)
        concl = r.get("conclusion") or []
        ev = []
        for c in concl[:3]:
            ev.append("· " + str(c).replace("\n", " ")[:400])
        text = "\n".join(ev)
        dt = time.time() - t0
        if len(MINE_CACHE) > 200:
            MINE_CACHE.clear()
        MINE_CACHE[q] = (text, dt)
        return text, dt
    except Exception as e:
        print("mine 出错:", e, flush=True)
        return "", time.time() - t0


def generate(messages, max_tokens, temperature):
    question = last_user(messages)
    evidence, dig_sec = dig(question)

    msgs = normalize(messages)
    if not any(m["role"] == "system" for m in msgs):
        msgs = [{"role": "system", "content": PERSONA}] + msgs

    if evidence:
        # 有源码证据：追加到 system，让模型基于事实组织
        msgs[-1]["content"] = (
            "【从游戏源码里挖到的资料】\n" + evidence +
            "\n\n【殿下问的是】\n" + msgs[-1]["content"] if msgs[-1]["role"] == "user"
            else msgs[-1]["content"])
        if msgs[-1]["role"] != "user":
            msgs.append({"role": "user", "content": "请根据上面的资料回答。"})
        msgs[0]["content"] = (
            PERSONA + " 下面是可靠的源码资料，请据此回答，报具体数值和出处；"
            "资料里没有的就直说不知道，不要编。")

    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    if ids["input_ids"].shape[1] > 2000:
        ids["input_ids"] = ids["input_ids"][:, -2000:]
        ids["attention_mask"] = ids["attention_mask"][:, -2000:]
    with torch.no_grad():
        out = model.generate(
            **ids, max_new_tokens=min(max_tokens, 400),
            do_sample=temperature > 0.05,
            temperature=max(temperature, 0.05), top_p=0.9,
            repetition_penalty=1.05, pad_token_id=tok.eos_token_id)
    n = out.shape[1] - ids["input_ids"].shape[1]
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    return ans, int(n), len(evidence), dig_sec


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
    return {"ok": True, "backend": "cpu-bf16", "mine": mine is not None}


def sse(cid, mdl, delta, finish=None):
    d = {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()),
         "model": mdl,
         "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return "data: " + json.dumps(d, ensure_ascii=False) + "\n\n"


@app.post("/v1/chat/completions")
def chat(req: ChatReq):
    cid = "chatcmpl-hades-%d" % int(time.time() * 1000)
    t_all = time.time()
    try:
        ans, n, evlen, dsec = generate(req.messages, req.max_tokens, req.temperature)
    except Exception as e:
        import traceback
        traceback.print_exc()
        ans, n, evlen, dsec = "呃……我这边出了点岔子，殿下。", 0, 0, 0
    print("[req] %s ev=%d dig=%.1fs total=%.1fs"
          % ((last_user(req.messages) or "")[:30], evlen, dsec, time.time() - t_all), flush=True)

    if req.stream:
        def gen():
            yield sse(cid, req.model, {"role": "assistant", "content": ""})
            step = 24
            for i in range(0, len(ans), step):
                yield sse(cid, req.model, {"content": ans[i:i + step]})
            yield sse(cid, req.model, {}, "stop")
            yield "data: [DONE]\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")

    return {"id": cid, "object": "chat.completion", "model": req.model,
            "choices": [{"index": 0,
                         "message": {"role": "assistant", "content": ans},
                         "finish_reason": "stop"}],
            "usage": {"completion_tokens": n, "evidence_chars": evlen,
                      "dig_seconds": round(dsec, 2)}}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
'''

sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(SVC.encode('utf-8'))
sftp.close()
print('服务已更新（mine 预检索 + 7B 生成 + SSE）')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

print('=== 等待就绪（含 mine 加载）===')
for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if '"ok"' in r:
        print('  [%3ds] %s' % ((i + 1) * 10, r[:80]))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
c.close()
