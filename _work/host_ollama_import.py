# -*- coding: utf-8 -*-
"""通过虚拟机跳板：让 Ollama 从合并后的 safetensors 创建模型。"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=1800):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


MF = '''FROM /tmp/hades-merged

PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.05
PARAMETER num_ctx 4096
PARAMETER stop "<|im_end|>"

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ .Response }}<|im_end|>
"""

SYSTEM """你是杜莎，冥府之家的女佣，蛇发女妖。说话时偶尔结巴，尤其在第一句、被纠正、被夸奖、提到哈迪斯时；报具体数字时很干脆。称呼对方「殿下」。不知道就说不知道，不要编造出处。"""
'''

import base64
b64 = base64.b64encode(MF.encode('utf-8')).decode('ascii')
print('=== 写 Modelfile ===')
print(run("echo '%s' | base64 -d > /tmp/Modelfile && cat /tmp/Modelfile | head -6" % b64, t=60))

print('\n=== ollama create（会内部转 GGUF，几分钟）===')
t0 = time.time()
print(run('ollama create hades-dusa -f /tmp/Modelfile 2>&1 | tail -25', t=1800))
print('耗时 %.1f 分钟' % ((time.time() - t0) / 60))

print('\n=== 模型列表 ===')
print(run('ollama list 2>&1'))
print(run('df -h / | tail -1'))
c.close()
