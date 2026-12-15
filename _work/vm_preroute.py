# -*- coding: utf-8 -*-
"""加前置路由：@我时先问本地 7B，有把握就直接回，否则原样走 DSH。

最小侵入：
  · 新增一个 askLocalHades() 函数
  · 在 handleIncoming 的 direct 分支前插一段调用
  · 失败/超时/没把握 → 完全走原来的路，行为不变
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


P = '/C:/qq-bridge/src/bridge.js'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    src = f.read().decode('utf-8', 'replace')

STAMP = time.strftime('%Y%m%d-%H%M%S')
with sftp.open(P + '.bak-preroute-' + STAMP, 'w') as f:
    f.write(src.encode('utf-8'))
print('备份: bridge.js.bak-preroute-%s' % STAMP)

# ── 1) 新增 askLocalHades：放在 sendToQQ 定义之前 ──
anchor = '  function sendToQQ(key, msg, { ai = false } = {}) {'
helper = '''  // ── 本地微调模型（hades-dusa）前置路由 ──────────────────────────────
  // 只负责「这个问题答案是什么」：会先挖游戏源码，再让 7B 用人话组织。
  // 它不参与唤醒/潜水/工具链，所以必须先于 DSH 判定、命中就自己回掉。
  const LOCAL_HADES_URL = 'http://127.0.0.1:8090/v1/chat/completions';
  const LOCAL_HADES_TIMEOUT = 25000;
  const LOCAL_HADES_CONFIDENT_EVIDENCE = 60;   // 至少挖到 60 字证据才算有把握

  async function askLocalHades(question) {
    const q = String(question || '').trim();
    if (!q || q.length > 300) return null;      // 太长的不归它管
    const t0 = Date.now();
    try {
      const resp = await fetch(LOCAL_HADES_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: [{ role: 'user', content: q }],
          max_tokens: 200,
          temperature: 0.6
        }),
        signal: AbortSignal.timeout(LOCAL_HADES_TIMEOUT)
      });
      if (!resp.ok) {
        log(`本地模型 HTTP ${resp.status}，回退云端`);
        return null;
      }
      const data = await resp.json();
      const text = String(data?.choices?.[0]?.message?.content || '').trim();
      const evidence = Number(data?.usage?.evidence_chars || 0);
      if (!text) return null;
      // 没挖到证据 = 知识库里没有，交给云端（它会用工具自己查）
      if (evidence < LOCAL_HADES_CONFIDENT_EVIDENCE) {
        log(`本地模型无证据(${evidence}字)，回退云端：${q.slice(0, 30)}`);
        return null;
      }
      // 自认答不上来也回退
      if (/不知道|查不到|没找着|没记|算不出来/.test(text) && text.length < 40) {
        log(`本地模型自认不知道，回退云端：${q.slice(0, 30)}`);
        return null;
      }
      log(`本地模型命中 (${Date.now() - t0}ms，证据${evidence}字)：${text.slice(0, 60)}`);
      return text;
    } catch (error) {
      log(`本地模型调用失败(${error?.name || error})，回退云端`);
      return null;
    }
  }

''' + anchor

if 'askLocalHades' in src:
    print('!! 已经加过了')
    sftp.close()
    sys.exit(0)

if anchor not in src:
    print('!! sendToQQ 锚点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(anchor, helper, 1)
print('已插入 askLocalHades')

# ── 2) 在 direct 分支前插调用 ──
old = '''      // 触发成功：进入活跃，贴最近上下文 + 当前消息 + 人格（仅此一次），让 AI 回复
      enterActive(key);'''
new = '''      // 触发成功前，先让本地微调模型试一把：它只答知识题，有源码证据才回。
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

      // 触发成功：进入活跃，贴最近上下文 + 当前消息 + 人格（仅此一次），让 AI 回复
      enterActive(key);'''

if old not in src:
    print('!! direct 分支锚点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(old, new, 1)
print('已插入前置路由调用')

with sftp.open(P, 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
r = run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')
print(r[:500] or '(通过)')

if r.strip():
    print('\n!! 语法不通过，不重启')
    sys.exit(1)

print('\n=== 重启 bridge ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(3100 未起)')
print('\n=== 日志 ===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 8"')[:800])
c.close()
