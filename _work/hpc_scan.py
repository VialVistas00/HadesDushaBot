# -*- coding: utf-8 -*-
"""只读扫描 /home/cyp，看清有哪些东西、各自属于哪个项目。"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== ~ 顶层（含大小与时间）===')
print(run("cd ~ && du -sm * .[a-z]* 2>/dev/null | sort -rn | head -30"))

print('\n=== 散落的文件（非目录，按时间）===')
print(run("cd ~ && ls -lat --time-style=+%m-%d_%H:%M | grep -v '^d' | head -30"))

print('\n=== 各目录里是什么（有没有 git / 项目特征文件）===')
for d in run("cd ~ && ls -d */ 2>/dev/null").split():
    d = d.rstrip('/')
    info = run("cd ~/%s 2>/dev/null && "
               "printf '  files=%%s  ' $(ls -1 | wc -l) && "
               "( [ -d .git ] && printf 'git ' ; "
               "  ls *.md *.txt *.json *.yaml *.yml *.toml 2>/dev/null | head -3 | tr '\\n' ' ' ; "
               "  ls *.py *.js *.mjs *.sh 2>/dev/null | head -3 | tr '\\n' ' ' ) && echo" % d)
    print('%-22s %s' % (d, info[:110]))

c.close()
