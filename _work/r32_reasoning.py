# -*- coding: utf-8 -*-
"""确认 Intern AI 对 reasoning_effort / reasoning 参数是否兼容（避免切过去后 400）。"""
import io, sys, json, urllib.request, urllib.error
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KEY = 'sk-PLACEHOLDER'
URL = 'https://discovery-api.intern-ai.org.cn/v1/chat/completions'


def call(extra, label):
    payload = {
        'model': 'deepseek-v4.1-flash-1017',
        'messages': [{'role': 'user', 'content': '只回复：好'}],
        'max_tokens': 512,
    }
    payload.update(extra)
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode())
            c = d['choices'][0]['message'].get('content', '')
            print(f'  [{label}] {r.status} OK  reply={c[:30]!r}')
            return True
    except urllib.error.HTTPError as e:
        print(f'  [{label}] {e.code} {e.read().decode()[:200]}')
    except Exception as e:
        print(f'  [{label}] {type(e).__name__}: {e}')
    return False


print('=== 兼容性测试 ===')
call({}, '基线')
call({'reasoning_effort': 'low'}, 'reasoning_effort=low')
call({'reasoning_effort': 'none'}, 'reasoning_effort=none')
call({'reasoning': {'effort': 'off'}}, 'reasoning.effort=off')
call({'reasoning_effort': 'off'}, 'reasoning_effort=off')
