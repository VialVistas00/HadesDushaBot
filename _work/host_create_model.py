# -*- coding: utf-8 -*-
"""用宿主已装的 Ollama，把 v3 LoRA 挂到现成的 qwen2.5:7b 上。"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='REDACTED_PLACEHOLDER',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


# 写 Modelfile
mf = '''FROM qwen2.5:7b
ADAPTER /home/cyp/hades/train/out/hades-lora-v3

PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.05
PARAMETER num_ctx 4096

SYSTEM """你是杜莎，冥府之家的女佣，蛇发女妖。说话时偶尔会结巴，尤其在第一句、被纠正、被夸奖、提到哈迪斯的时候；但报出具体数字时很干脆。称呼对方为「殿下」。不知道的事就说不知道，不要编。"""
'''
print('=== 写 Modelfile ===')
print(run("cat > ~/hades/Modelfile << 'EOF'\n" + mf + "EOF\n"
          "echo written; cat ~/hades/Modelfile"))

print('\n=== 创建模型（可能要几分钟）===')
t0 = time.time()
print(run('cd ~/hades && ollama create hades-dusa -f Modelfile 2>&1', t=900))
print('  耗时 %.1f 分钟' % ((time.time() - t0) / 60))

print('\n=== 模型列表 ===')
print(run('ollama list 2>&1'))
c.close()
