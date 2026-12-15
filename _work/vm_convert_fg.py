# -*- coding: utf-8 -*-
"""前台跑 GGUF 转换（base -> f16），实时回传进度。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


PY = r'D:\Users\HPCT\tools\python\python.exe'.replace('D:\\Users', 'C:\\Users')
WORK = r'D:\models\gguf'
MODEL = r'D:\models\Qwen2.5-7B-Instruct'

print('=== 先手动跑一次，抓前 30 秒输出看会不会崩 ===', flush=True)
cmd = '"%s" "%s\\convert_hf_to_gguf.py" "%s" --outfile "%s\\base-f16.gguf" --outtype f16' % (
    PY, WORK, MODEL, WORK)
print('cmd:', cmd[:150], flush=True)

_, out, err = c.exec_command(cmd, timeout=60)
ch = out.channel
buf = ''
t0 = time.time()
while time.time() - t0 < 45:
    if ch.recv_ready():
        buf += ch.recv(8192).decode('utf-8', 'replace')
    if ch.exit_status_ready() and not ch.recv_ready():
        break
    time.sleep(1)

print('\n--- 输出（前 1500 字）---')
print(buf[:1500])
print('\n--- exit_status:', ch.exit_status_ready(), '---')
print('\n=== f16 文件是否开始写 ===')
print(run('powershell -NoProfile -Command "(Get-Item D:\\models\\gguf\\base-f16.gguf -EA SilentlyContinue).Length"') or '(没有)')
c.close()
