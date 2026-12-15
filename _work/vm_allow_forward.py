# -*- coding: utf-8 -*-
"""让 reserved2 模式也自动转发（本地模型不会调工具，只能靠 bridge 转发）。

安全前提：12594 行已经有 `if (sendToolSucceeded) continue`，
agent 真调了工具的情况下不会重复发送。
"""
import json, os, sys, time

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


P = '/C:/qq-bridge/src/bridge.js'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 备份
STAMP = time.strftime('%Y%m%d-%H%M%S')
with sftp.open(P + '.bak-authorward-' + STAMP, 'w') as f:
    f.write(src.encode('utf-8'))
print('已备份 bridge.js.bak-authorward-%s' % STAMP)

# 1) 改 isSocialEnabled：reserved2 也算
old_fn = '''  function isSocialEnabled() {
    return currentMode === 'reserved' && cfg.social?.enabled !== false;'''
new_fn = '''  function isSocialEnabled() {
    // 本地微调模型（hades-dusa）不会调用 qq_send_message 工具，只会输出文本。
    // 若仍按 reserved2 的「靠工具发送」语义，回复会被当成内部输出丢掉、群里收不到。
    // 所以 reserved2 且 provider 为本地时，允许 bridge 自动转发（sendToolSucceeded 已判重）。
    if (currentMode === 'reserved2' && String(cfg.dsh?.provider || '').startsWith('local-hades')) {
      return true;
    }
    return currentMode === 'reserved' && cfg.social?.enabled !== false;'''
if old_fn not in src:
    print('!! isSocialEnabled 锚点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(old_fn, new_fn)
print('已改 isSocialEnabled')

# 2) planSocialTimeline 依赖 cfg.social，reserved2 下 social 段是空的，给个默认
old_plan = 'const timeline = planSocialTimeline(plain, cfg.social);'
new_plan = 'const timeline = planSocialTimeline(plain, cfg.social ?? cfg.socialV2 ?? {});'
if old_plan in src:
    src = src.replace(old_plan, new_plan)
    print('已修 planSocialTimeline 参数')

with sftp.open(P, 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
print(run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')[:400] or '(无输出=通过)')

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 新日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')[:900])
c.close()
