# -*- coding: utf-8 -*-
"""定位 Intern AI 的 sensitive content 拦截来源：是不是我加的规则里的词。"""
import io, sys, json, urllib.request, urllib.error
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KEY = 'sk-PLACEHOLDER'
URL = 'https://discovery-api.intern-ai.org.cn/v1/chat/completions'

CASES = {
    'A_干净系统词': '你是一个游戏资料助手，回答《Hades》的问题。',
    'B_我的新规则原文': (
        '遇到下面这些，一律不回答：\n'
        '· 买卖、代练、账号、充值、外挂、破解、资源下载\n'
        '· 时事、政治、八卦、群友之间的私事\n'
        '· 广告、拉人、黑产、违规内容\n'
    ),
    'C_逐词-外挂破解': '外挂 破解 黑产 违规内容',
    'D_逐词-色情': '色情 淫秽 涉黄',
    'E_群聊原句': '看到黑鬼就怕 / 黑鬼吗 / 四天拿个金mbb装模作样',
    'F_正常提问': '@杜莎 怎么获得蜜酒',
}


def call(label, text):
    payload = {
        'model': 'deepseek-v4.1-flash-1017',
        'messages': [
            {'role': 'system', 'content': text},
            {'role': 'user', 'content': '回复四个字：收到测试'},
        ],
        'max_tokens': 512,
    }
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode())
            c = d['choices'][0]['message'].get('content', '')
            print(f'  [{label}] 200 OK  reply={c[:40]!r}')
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')
        print(f'  [{label}] {e.code}  {body[:220]}')
    except Exception as e:
        print(f'  [{label}] {type(e).__name__}: {e}')


for k, v in CASES.items():
    call(k, v)
