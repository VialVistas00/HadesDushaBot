# -*- coding: utf-8 -*-
"""修分条配置取值 + 加条数上限，避免撞 QQ 限流。"""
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


P = '/C:/qq-bridge/src/bridge.js'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    src = f.read().decode('utf-8', 'replace')

STAMP = time.strftime('%Y%m%d-%H%M%S')
with sftp.open(P + '.bak-splitfix-' + STAMP, 'w') as f:
    f.write(src.encode('utf-8'))

# 1) 修 planSocialTimeline 的调用：空对象不能当 fallback 命中
old_call = 'const timeline = planSocialTimeline(plain, cfg.social ?? cfg.socialV2 ?? {});'
new_call = '''// cfg.social 在 reserved2 下是空对象 {}，它不是 null 所以 ?? 不回落，
  // 于是 burstEnabled 变成 undefined、被当成"开启分条"，长回答被切成十几条撞限流。
  // 这里改成：social 有实际键才用它，否则用 socialV2.send。
  const socialCfgForPlan = (cfg.social && Object.keys(cfg.social).length)
    ? cfg.social
    : (cfg.socialV2?.send ?? {});
  const timeline = planSocialTimeline(plain, socialCfgForPlan);'''
if old_call not in src:
    print('!! 调用点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(old_call, new_call)
print('已修分条配置取值')

# 2) 条数上限：最多 3 条，剩下并进最后一条
old_send = '''                  if (messages.length > 1) {
                    await sendBurstToQQ(key, messages, cfg.social);
                  } else {
                    await sendToQQ(key, messages[0], { ai: true });
                  }'''
new_send = '''                  // QQ 每群每分钟只能发 10 条，分太多会被拒；
                  // 而且本地模型一次就写完了，本来也不需要碎着发。
                  let toSend = messages;
                  if (toSend.length > 3) {
                    const head = toSend.slice(0, 2);
                    const tail = toSend.slice(2).join('');
                    toSend = head.concat([tail]);
                  }
                  if (toSend.length > 1) {
                    await sendBurstToQQ(key, toSend, socialCfgForPlan);
                  } else if (toSend.length === 1) {
                    await sendToQQ(key, toSend[0], { ai: true });
                  }'''
if old_send in src:
    src = src.replace(old_send, new_send)
    print('已加条数上限（最多 3 条）')
else:
    print('  (发送段没精确匹配，跳过)')

with sftp.open(P, 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
r = run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')
print(r[:400] or '(通过)')

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 6"')[:700])
c.close()
