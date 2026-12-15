# -*- coding: utf-8 -*-
"""把证据预处理成人话，模型只负责组织语言，不用自己从技术格式里提取。"""
import os, sys, time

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


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 替换整个 dig()：把挖到的结论整理成「一句话事实」
OLD = src[src.index('def dig(question):'):src.index('def generate(')]
NEW = '''def prettify(line):
    """把 mine 的技术格式转成人能直接抄的一句话。

    例：TemporaryBoonRarityTrait（TraitData.lua:20083）：RarityBonus={RareBonus=1, EpicBonus=0.25}
    -> 阿里阿德涅的纱线：RarityBonus 里 RareBonus 是 1，EpicBonus 是 0.25（出处 TraitData.lua:20083）
    """
    s = str(line).replace("\\n", " ").strip()
    if not s:
        return ""

    # 【配方库】开头的是解锁链，保留原文（它本来就是中文）
    if s.startswith("【配方库】") or "解锁方式" in s:
        return s[:600]

    m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\\s*[（(]([^）)]+)[）)]\\s*[：:]\\s*(.+)$", s)
    if not m:
        return s[:320]
    ident, loc, body = m.group(1), m.group(2), m.group(3)
    cn = zh_name(ident)
    label = ("%s（%s）" % (cn, ident)) if cn else ident

    # RarityBonus={RareBonus=1, EpicBonus=0.25} -> 展开成自然语言
    def expand(mm):
        key, inner = mm.group(1), mm.group(2)
        pairs = re.findall(r"([A-Za-z]+)\\s*=\\s*([\\d.]+)", inner)
        if not pairs:
            return body
        parts = ["%s 是 %s" % (k, v) for k, v in pairs]
        return key + " 里 " + "，".join(parts)

    body2 = re.sub(r"([A-Za-z]+)\\s*=\\s*\\{([^}]*)\\}", expand, body)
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
        for line in concl[:3]:
            p = prettify(line)
            if p and p not in facts:
                facts.append(p)
        text = "\\n".join("- " + x for x in facts)
        dt = time.time() - t0
        if len(MINE_CACHE) > 200:
            MINE_CACHE.clear()
        MINE_CACHE[q] = (text, dt)
        return text, dt
    except Exception as e:
        print("mine 出错:", e, flush=True)
        return "", time.time() - t0


'''
src = src.replace(OLD, NEW)

# prompt 也调整：明确「第一行就是答案」
OLD_PROMPT = '''        user_q = last_user(messages).strip()
        msgs[-1]["content"] = (
            "资料库里查到的东西如下（里面的英文标识符，就是殿下说的那个东西的内部名）：\\n"
            + evidence
            + "\\n\\n殿下问：" + user_q
            + "\\n\\n请直接拿资料里的数值和出处回答，别绕弯；资料里确实没有的，就说不知道。")
        msgs[0]["content"] = (
            PERSONA + " 你手上有一份从游戏源码里挖出来的资料，"
            "它对应的就是殿下问的那个东西。照着资料答，数值和出处都报出来。"
            "资料里没有的别编。")'''

NEW_PROMPT = '''        user_q = last_user(messages).strip()
        msgs[-1]["content"] = (
            "查到的事实（第一行就是答案，照着说）：\\n"
            + evidence
            + "\\n\\n殿下问：" + user_q + "\\n请用一两句话回答，把上面的数值和出处带上。")
        msgs[0]["content"] = (
            PERSONA + " 你手上已经有查到的结果了，直接照着说就行，不用自己推算。")'''

if OLD_PROMPT in src:
    src = src.replace(OLD_PROMPT, NEW_PROMPT)
else:
    print('  (prompt 段没精确匹配，跳过)')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('服务已更新（证据预整理成人话）')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if '"ok"' in r:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
c.close()
