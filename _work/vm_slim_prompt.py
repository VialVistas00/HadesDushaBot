# -*- coding: utf-8 -*-
"""精简 prompt：缩短 system 和 evidence，减少 prefill 开销。"""
import os, sys, time, json

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 1) system 精简（原来带一长串人设说明，占 token）
old_persona = '''PERSONA = ("你是杜莎，冥府之家的女佣，蛇发女妖。说话时偶尔结巴，"
           "尤其在第一句、被纠正、被夸奖、提到哈迪斯时；报具体数字时很干脆。"
           "称呼对方「殿下」。")'''
new_persona = '''PERSONA = "你是杜莎，冥府的蛇发女妖女佣。称对方「殿下」。答话简短，报数值要干脆，不确定就说不知道。"'''
if old_persona in src:
    src = src.replace(old_persona, new_persona)
    print('system 已精简')

# 2) 证据 2 条 × 150 字
src = src.replace('for line in concl[:2]:', 'for line in concl[:2]:')
src = src.replace('ev.append("- " + s[:220])', 'ev.append("- " + s[:150])')

# 3) 拼装提示也压缩
old_p = '''        msgs[-1]["content"] = (
            "查到的事实（第一行就是答案，照着说）：\\n"
            + evidence
            + "\\n\\n殿下问：" + user_q + "\\n用一句话回答，带上数值和出处，别铺开。")
        msgs[0]["content"] = (
            PERSONA + " 你手上已经有查到的结果了，直接照着说就行，不用自己推算。")'''
new_p = '''        msgs[-1]["content"] = (
            "事实：\\n" + evidence
            + "\\n问：" + user_q + "\\n一句话回答，带数值和出处。")
        msgs[0]["content"] = PERSONA + " 照资料答，别推算。"'''
if old_p in src:
    src = src.replace(old_p, new_p)
    print('提示词已压缩')
else:
    print('  (提示段没精确匹配)')

# 4) 输入上限从 2000 降到 1200
src = src.replace('if ids["input_ids"].shape[1] > 2000:',
                  'if ids["input_ids"].shape[1] > 1200:')
src = src.replace('ids["input_ids"] = ids["input_ids"][:, -2000:]',
                  'ids["input_ids"] = ids["input_ids"][:, -1200:]')
src = src.replace('ids["attention_mask"] = ids["attention_mask"][:, -2000:]',
                  'ids["attention_mask"] = ids["attention_mask"][:, -1200:]')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(4)
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break

print('\n=== 再测 5 条 ===')
QS = ['神圣攻击的加成是多少', '阿里阿德涅的纱线提升多少稀有度',
      '极速砍杀的持续时间', '心动打击提升多少', '今天天气怎么样']
for i, q in enumerate(QS, 1):
    body = json.dumps({"messages": [{"role": "user", "content": q}],
                       "max_tokens": 120, "temperature": 0.6}, ensure_ascii=False)
    t0 = time.time()
    r = run('curl -s --max-time 200 -X POST http://127.0.0.1:8090/v1/chat/completions '
            '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'), t=250)
    dt = time.time() - t0
    try:
        d = json.loads(r)
        ans = d['choices'][0]['message']['content']
        u = d.get('usage', {})
        print('  [%d] %.1fs dig=%ss | %s' % (i, dt, u.get('dig_seconds'),
                                             ans.replace('\n', ' ')[:80]))
    except Exception as e:
        print('  [%d] %.1fs 失败 %s' % (i, dt, r[:120]))
c.close()
