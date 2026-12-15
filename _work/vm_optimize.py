# -*- coding: utf-8 -*-
"""性能优化：剥离 DSH 注入前缀、减少证据与输出长度。

同时后台启动 CUDA torch 断点续传（为用上 4090 做准备）。
"""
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

# ── 1) 加一个清洗函数：剥掉 DSH 注入的【当前时间】等前缀 ──
anchor = 'def last_user(messages):'
clean_fn = '''def clean_query(text):
    """DSH 会在消息前面塞【当前时间】【会话信息】之类的块，直接拿去检索会拖慢 mine。
    只保留真正的问题部分。"""
    if not text:
        return ""
    t = text
    # 去掉【xxx】整块及其后到换行的内容
    t = re.sub(r"【[^】]{1,20}】[^\\n]*\\n?", " ", t)
    # 去掉 [xxx] 方括号前缀
    t = re.sub(r"[\\[（(](?:当前时间|会话|系统|注)[^\\]）)]{0,40}[\\]）)]\\s*", " ", t)
    t = re.sub(r"\\s{2,}", " ", t).strip()
    # 有多行时取最长的一行当作实质问题（短行往往是元信息）
    lines = [x.strip() for x in t.split("\\n") if len(x.strip()) > 1]
    if not lines:
        return t[:200]
    return max(lines, key=len)[:200]


def last_user(messages):'''
if anchor in src and 'def clean_query' not in src:
    src = src.replace(anchor, clean_fn, 1)
    print('已加 clean_query')

# ── 2) last_user 返回前先清洗 ──
old_lu = '''def last_user(messages):
    """取最后一条 user 消息当检索 query。"""
    for m in reversed(messages or []):
        if (m.get("role") or "").lower() == "user":
            return flatten_content(m.get("content"))
    return ""'''
new_lu = '''def last_user(messages):
    """取最后一条 user 消息的实质内容当检索 query。"""
    for m in reversed(messages or []):
        if (m.get("role") or "").lower() == "user":
            return clean_query(flatten_content(m.get("content")))
    return ""'''
if old_lu in src:
    src = src.replace(old_lu, new_lu)
    print('已改 last_user')
else:
    print('  (last_user 锚点没匹配，跳过)')

# ── 3) 证据收窄到 2 条、每条 220 字 ──
src = src.replace('for line in concl[:3]:', 'for line in concl[:2]:')
src = src.replace('ev.append("- " + s[:320])', 'ev.append("- " + s[:220])')

# ── 4) 默认 max_tokens 降到 150，并要求简短 ──
src = src.replace('max_tokens: int = 320', 'max_tokens: int = 150')
src = src.replace('min(max_tokens, 400)', 'min(max_tokens, 200)')
src = src.replace('"\\n\\n殿下问：" + user_q + "\\n请用一两句话回答，把上面的数值和出处带上。"',
                  '"\\n\\n殿下问：" + user_q + "\\n用一句话回答，带上数值和出处，别铺开。"')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('服务已优化')

print('\n=== 重启本地服务 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

# ── 5) 后台启动 CUDA torch 断点续传 ──
DL = '''# -*- coding: utf-8 -*-
"""断点续传下载 torch cu124 Windows wheel（用上 4090 的前提）。"""
import os, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

URL = "https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl"
DEST = r"D:\\venvs\\wheels\\torch-cu124.whl"
os.makedirs(os.path.dirname(DEST), exist_ok=True)
LOG = r"D:\\venvs\\torch_dl.log"

def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(m + "\\n")

for attempt in range(60):
    have = os.path.getsize(DEST) if os.path.exists(DEST) else 0
    if have > 2400 * 1024 * 1024:
        log("完成 %d MB" % (have // 1048576)); break
    req = urllib.request.Request(URL)
    if have:
        req.add_header("Range", "bytes=%d-" % have)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            mode = "ab" if have else "wb"
            with open(DEST, mode) as f:
                n = have
                t0 = time.time()
                while True:
                    c = r.read(1048576)
                    if not c:
                        break
                    f.write(c); n += len(c)
                    if time.time() - t0 > 240:
                        log("分段 %d MB" % (n // 1048576)); t0 = time.time()
                    if n > 2400 * 1024 * 1024:
                        break
    except Exception as e:
        log("第 %d 轮中断: %s" % (attempt + 1, str(e)[:80]))
        time.sleep(5)
log("DONE %d MB" % ((os.path.getsize(DEST) if os.path.exists(DEST) else 0) // 1048576))
'''
sftp = c.open_sftp()
with sftp.open('D:/models/dl_torch.py', 'w') as f:
    f.write(DL.encode('utf-8'))
sftp.close()
run('schtasks /delete /tn HadesTorchDl /f 2>nul', t=60)
run('schtasks /create /tn HadesTorchDl /tr "C:\\Users\\HPCT\\tools\\python\\python.exe D:\\models\\dl_torch.py" /sc once /st 23:52 /f', t=60)
print('\n后台 torch 下载:', run('schtasks /run /tn HadesTorchDl 2>&1', t=60))

print('\n=== 等本地服务就绪 ===')
for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if '"ok"' in r:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
c.close()
