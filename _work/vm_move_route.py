# -*- coding: utf-8 -*-
"""把前置路由挪到普通聊天分支（deliverPrompt 之前），之前插在 social 分支是错的。"""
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
with sftp.open(P + '.bak-preroute2-' + STAMP, 'w') as f:
    f.write(src.encode('utf-8'))
print('备份: bridge.js.bak-preroute2-%s' % STAMP)

# 1) 先撤掉上次插错位置的那段
old_block = '''      // 触发成功前，先让本地微调模型试一把：它只答知识题，有源码证据才回。
      // 命中就直接发出去、跳过 DSH（省钱、快、人格稳）；没命中就原样走下面的流程。
      if (direct && currentMode !== 'silent') {
        const localAnswer = await askLocalHades(plainContent);
        if (localAnswer) {
          try {
            await sendToQQ(key, localAnswer, { ai: true });
            appendSummary(key, sender, textContent, plainContent, isOwner, mediaList, messageRef);
            log(`本地模型已直接回复 ${key}`);
            return;
          } catch (error) {
            log(`本地模型回复发送失败，转云端：${error?.message ?? error}`);
          }
        }
      }

'''
if old_block in src:
    src = src.replace(old_block, '', 1)
    print('已撤掉插错位置的代码')
else:
    print('  (旧插入块没找到，可能已被替换)')

# 2) 找到普通聊天路径的 deliverPrompt，在它前面插
old2 = '''    if (!dshReady) await sendQueueHintOnce(key);
    const result = await deliverPrompt(key, promptText, { media: mediaList });'''
new2 = '''    // ── 本地微调模型前置路由 ──────────────────────────────────────
    // 只接管「明确的游戏知识提问」：有源码证据才回，命中就跳过 DSH。
    // 这样既能绕开云端偶发的敏感内容误判，也省 token、延迟低。
    if (direct) {
      const localAnswer = await askLocalHades(plainContent);
      if (localAnswer) {
        try {
          await sendToQQ(key, localAnswer, { ai: true });
          log(`本地模型已直接回复 ${key}：${localAnswer.slice(0, 60)}`);
          return;
        } catch (error) {
          log(`本地模型回复发送失败，转云端：${error?.message ?? error}`);
        }
      }
    }

    if (!dshReady) await sendQueueHintOnce(key);
    const result = await deliverPrompt(key, promptText, { media: mediaList });'''

if old2 not in src:
    print('!! deliverPrompt 锚点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(old2, new2, 1)
print('已插到普通聊天路径（deliverPrompt 前）')

with sftp.open(P, 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
r = run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')
print(r[:500] or '(通过)')
if r.strip():
    print('!! 语法不通过')
    sys.exit(1)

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
