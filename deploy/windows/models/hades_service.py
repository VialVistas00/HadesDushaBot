# -*- coding: utf-8 -*-
"""杜莎本地推理服务：mine 挖源码 + 7B 组织答案，OpenAI 兼容 + SSE 流式。"""
import json, os, re, sys, time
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

PERSONA = "你是杜莎，冥府的蛇发女妖女佣。称对方「殿下」。答话简短，报数值要干脆，不确定就说不知道。"

# ── identifier -> 中文名 反查表（模型只认中文名，不认英文标识符）──
ZH = {}
try:
    with open(r"D:\hades-kb\index\name_index.json", "r", encoding="utf-8") as _f:
        _idx = json.load(_f)
    for _g, _bucket in _idx.items():
        for _cn, _ids in _bucket.items():
            for _id in _ids:
                ZH.setdefault(_id, _cn)
    print("中文名映射 %d 条" % len(ZH), flush=True)
except Exception as _e:
    print("name_index 加载失败:", _e, flush=True)


def zh_name(ident):
    return ZH.get(ident, "")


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
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", DEVICE, flush=True)
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.bfloat16 if DEVICE == "cuda" else torch.bfloat16,
    device_map={"": 0} if DEVICE == "cuda" else "cpu",
    trust_remote_code=True, low_cpu_mem_usage=True,
    attn_implementation="sdpa" if DEVICE == "cuda" else "eager")
model = PeftModel.from_pretrained(model, ADAPTER)
model.eval()
if DEVICE == "cpu":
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


def clean_query(text):
    """DSH 会在消息前面塞【当前时间】【会话信息】之类的块，直接拿去检索会拖慢 mine。
    只保留真正的问题部分。"""
    if not text:
        return ""
    t = text
    # 去掉【xxx】整块及其后到换行的内容
    t = re.sub(r"【[^】]{1,20}】[^\n]*\n?", " ", t)
    # 去掉 [xxx] 方括号前缀
    t = re.sub(r"[\[（(](?:当前时间|会话|系统|注)[^\]）)]{0,40}[\]）)]\s*", " ", t)
    t = re.sub(r"\s{2,}", " ", t).strip()
    # 有多行时取最长的一行当作实质问题（短行往往是元信息）
    lines = [x.strip() for x in t.split("\n") if len(x.strip()) > 1]
    if not lines:
        return t[:200]
    return max(lines, key=len)[:200]


def last_user(messages):
    """取最后一条 user 消息的实质内容当检索 query。"""
    for m in reversed(messages or []):
        if (m.get("role") or "").lower() == "user":
            return clean_query(flatten_content(m.get("content")))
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


def prettify(line):
    """把 mine 的技术格式转成人能直接抄的一句话。

    例：TemporaryBoonRarityTrait（TraitData.lua:20083）：RarityBonus={RareBonus=1, EpicBonus=0.25}
    -> 阿里阿德涅的纱线：RarityBonus 里 RareBonus 是 1，EpicBonus 是 0.25（出处 TraitData.lua:20083）
    """
    s = str(line).replace("\n", " ").strip()
    if not s:
        return ""

    # 【配方库】开头的是解锁链，保留原文（它本来就是中文）
    if s.startswith("【配方库】") or "解锁方式" in s:
        return s[:600]

    m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*[（(]([^）)]+)[）)]\s*[：:]\s*(.+)$", s)
    if not m:
        return s[:320]
    ident, loc, body = m.group(1), m.group(2), m.group(3)
    cn = zh_name(ident)
    label = ("%s（%s）" % (cn, ident)) if cn else ident

    # RarityBonus={RareBonus=1, EpicBonus=0.25} -> 展开成自然语言
    def expand(mm):
        key, inner = mm.group(1), mm.group(2)
        pairs = re.findall(r"([A-Za-z]+)\s*=\s*([\d.]+)", inner)
        if not pairs:
            return body
        parts = ["%s 是 %s" % (k, v) for k, v in pairs]
        return key + " 里 " + "，".join(parts)

    body2 = re.sub(r"([A-Za-z]+)\s*=\s*\{([^}]*)\}", expand, body)
    body2 = body2.replace("；", "，")
    return "%s：%s（出处 %s）" % (label, body2, loc)


def dig(question):
    """挖源码，返回已整理成人话的事实。"""
    q = (question or "").strip()
    if not q or mine is None:
        return "", 0.0
    if q in MINE_CACHE:
        return MINE_CACHE[q]
    t0 = time.time()
    try:
        r = mine.mine(q, want_save=False)
        concl = r.get("conclusion") or []
        facts = []
        for line in concl[:2]:
            p = prettify(line)
            if p and p not in facts:
                facts.append(p)
        text = "\n".join("- " + x for x in facts)
        dt = time.time() - t0
        if len(MINE_CACHE) > 200:
            MINE_CACHE.clear()
        MINE_CACHE[q] = (text, dt)
        return text, dt
    except Exception as e:
        print("mine 出错:", e, flush=True)
        return "", time.time() - t0


def generate(messages, max_tokens, temperature, strict=False):
    question = messages[-1]["content"] if strict else last_user(messages)
    evidence, dig_sec = dig(question)
    if strict and not evidence:
        return "", 0, 0, dig_sec

    msgs = normalize(messages)
    if not any(m["role"] == "system" for m in msgs):
        msgs = [{"role": "system", "content": PERSONA}] + msgs

    if evidence:
        # 关键：证据里是英文内部标识符（如 TemporaryBoonRarityTrait），
        # 玩家说的中文名（阿里阿德涅的纱线）不在里面，不点明的话模型会当成两回事。
        user_q = question.strip()
        msgs[-1]["content"] = (
            "事实：\n" + evidence
            + "\n问：" + user_q + "\n一句话回答，带数值和出处。")
        msgs[0]["content"] = PERSONA + " 照资料答，别推算。"

    if strict:
        msgs[0]["content"] = PERSONA + " 只根据资料回答，资料不足以回答所问就只输出 NO_ANSWER，不要猜测。"
        msgs[-1]["content"] = "资料：\n" + evidence + "\n问题：" + question + "\n请简明解释，数值保留出处。"
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    if ids["input_ids"].shape[1] > 1500:
        ids["input_ids"] = ids["input_ids"][:, -1500:]
        ids["attention_mask"] = ids["attention_mask"][:, -1500:]
    with inference_lock, torch.no_grad():
        out = model.generate(
            **ids, max_new_tokens=min(max_tokens, 200),
            do_sample=temperature > 0.05,
            temperature=max(temperature, 0.05), top_p=0.9,
            repetition_penalty=1.05, pad_token_id=tok.eos_token_id, use_cache=True)
    n = out.shape[1] - ids["input_ids"].shape[1]
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    return ans, int(n), len(evidence), dig_sec


sys.path.insert(0, r"D:/hades-kb/v5")
import dusa_kb
app = FastAPI()
import threading
from functools import lru_cache
inference_lock = threading.RLock()

from pathlib import Path
@lru_cache(maxsize=256)
@torch.inference_mode()
def classify(q, topic):
    prompt = tok.apply_chat_template([{"role":"system","content":topic},
        {"role":"user","content":"玩家提问："+q+"\n是否属于本群游戏资料查询？"}],
        tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt").to(DEVICE)
    with inference_lock, model.disable_adapter():
        output = model.generate(**inputs, do_sample=False, max_new_tokens=2,
            pad_token_id=tok.eos_token_id)
    label = tok.decode(output[0,inputs.input_ids.shape[1]:], skip_special_tokens=True).strip()
    return label.rstrip("。.!！") == "是"

def related(q):
    return classify(q, Path(__file__).with_name("dusa-topic.txt").read_text(encoding="utf8"))

class HadesRequest(BaseModel):
    question: str
    check_only: bool = False

import dusa_fallback

@torch.inference_mode()
def complete_local(system, query, limit):
    prompt=tok.apply_chat_template([{"role":"system","content":system},
        {"role":"user","content":query}],tokenize=False,add_generation_prompt=True)
    ids=tok(prompt,return_tensors="pt").to(DEVICE)
    with inference_lock, model.disable_adapter():
        output=model.generate(**ids,max_new_tokens=limit,do_sample=False,
            repetition_penalty=1.05,pad_token_id=tok.eos_token_id,use_cache=True)
    return tok.decode(output[0,ids.input_ids.shape[1]:],skip_special_tokens=True).strip()

@app.post("/v1/hades/ask")
def hades_ask(req: HadesRequest):
    q = req.question.strip()
    if not 0 < len(q) <= 300 or not related(q):
        return {"related":False,"searched":False,"answer":""}
    if req.check_only:
        return {"related":True,"searched":False,"answer":""}
    hit = dusa_kb.retrieve(q)
    if hit and hit.get("answer"):
        return {"related":True,"searched":True,"evidence_chars":len(hit["answer"]),
                "retrieval":"cards-v5",**hit}
    return dusa_fallback.resolve(q,complete_local,dig)


class ChatReq(BaseModel):
    model: str = "hades-dusa"
    messages: list
    max_tokens: int = 150
    temperature: float = 0.7
    stream: bool = False


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "hades-dusa", "object": "model"}]}


@app.get("/health")
def health():
    return {"ok": True, "backend": DEVICE+"-bf16", "semantic": True, "local_fallback":True, "cards_v5": len(dusa_kb.CARDS), "mine": mine is not None}


def sse(cid, mdl, delta, finish=None):
    d = {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()),
         "model": mdl,
         "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return "data: " + json.dumps(d, ensure_ascii=False) + "\n\n"


@app.post("/v1/chat/completions")
def chat(req: ChatReq):
    cid = "chatcmpl-hades-%d" % int(time.time() * 1000)
    # 调试：把收到的每条消息 role + 前 300 字打出来，看清 DSH 到底发了什么
    try:
        with open(r"D:\models\req_dump.log", "a", encoding="utf-8") as _f:
            _f.write("\n===== %s  n=%d =====\n" % (time.strftime("%H:%M:%S"), len(req.messages or [])))
            for _i, _m in enumerate(req.messages or []):
                _role = _m.get("role")
                _txt = flatten_content(_m.get("content"))
                _f.write("[%d] %s: %s\n" % (_i, _role, _txt[:300].replace("\n", " | ")))
    except Exception:
        pass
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
