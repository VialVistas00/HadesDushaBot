# -*- coding: utf-8 -*-
"""
杜莎推理服务（虚拟机本地）。

24G 显存不需要量化，直接 fp16 加载 7B + LoRA：
  fp16 权重 15.6G + KV cache ~3G ≈ 19G / 24G

对外暴露 OpenAI 兼容接口，DSH 可以直接指向它。
"""
import json, os, sys, time, threading

os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, TextIteratorStreamer
from peft import PeftModel
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

BASE = r'D:\models\Qwen2.5-7B-Instruct'
ADAPTER = r'D:\models\hades-lora-v3'
PORT = int(os.environ.get('HADES_PORT', '8090'))

print('加载 tokenizer…', flush=True)
tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)

print('加载 base（fp16）…', flush=True)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.float16, device_map={'': 0}, trust_remote_code=True)
print('  用时 %.1fs  显存 %.1f GB' % (time.time() - t0,
                                   torch.cuda.memory_allocated() / 2**30), flush=True)

print('挂载 LoRA…', flush=True)
model = PeftModel.from_pretrained(model, ADAPTER)
model.eval()
print('  显存 %.1f GB' % (torch.cuda.memory_allocated() / 2**30), flush=True)
print('服务就绪，端口 %d' % PORT, flush=True)

app = FastAPI()


class ChatReq(BaseModel):
    model: str = 'hades-dusa'
    messages: list
    max_tokens: int = 512
    temperature: float = 0.7
    stream: bool = False


def gen(messages, max_tokens=512, temperature=0.7):
    ids = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inp = tok(ids, return_tensors='pt').to('cuda')
    with torch.no_grad():
        out = model.generate(
            **inp, max_new_tokens=max_tokens,
            do_sample=temperature > 0.05,
            temperature=max(temperature, 0.05),
            top_p=0.9, repetition_penalty=1.05,
            pad_token_id=tok.eos_token_id,
        )
    return tok.decode(out[0][inp['input_ids'].shape[1]:], skip_special_tokens=True).strip()


@app.get('/v1/models')
def models():
    return {'object': 'list', 'data': [{'id': 'hades-dusa', 'object': 'model'}]}


@app.get('/health')
def health():
    return {'ok': True, 'vram_gb': round(torch.cuda.memory_allocated() / 2**30, 1)}


@app.post('/v1/chat/completions')
def chat(req: ChatReq):
    t = time.time()
    text = gen(req.messages, req.max_tokens, req.temperature)
    return {
        'id': 'chatcmpl-hades',
        'object': 'chat.completion',
        'model': req.model,
        'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': text},
                     'finish_reason': 'stop'}],
        'usage': {'prompt_tokens': 0, 'completion_tokens': 0,
                  'total_tokens': 0, 'elapsed_s': round(time.time() - t, 2)},
    }


if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=PORT, log_level='warning')
