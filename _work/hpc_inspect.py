# -*- coding: utf-8 -*-
"""看清几处可疑项：两个 bug-survive、空的 home、散落的 probe 脚本。只读。"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== bug-survive vs bug_survive ===')
for d in ('bug-survive', 'bug_survive'):
    print('\n--- %s ---' % d)
    print(run("cd ~/%s 2>/dev/null && ls -la --time-style=+%%m-%%d_%%H:%%M | head -12 && "
              "echo '  [size]' && du -sm . 2>/dev/null | cut -f1" % d))

print('\n=== 两者的 git 提交（如果都是仓库）===')
for d in ('bug-survive', 'bug_survive'):
    print('  %-14s %s' % (d, run("cd ~/%s 2>/dev/null && git log -1 --format='%%h %%ad %%s' --date=short 2>&1 | head -1" % d)))

print('\n=== home 目录是什么 ===')
print(run("cd ~/home 2>/dev/null && ls -la --time-style=+%m-%d_%H:%M && echo '---' && find . -type f | head -5"))

print('\n=== 散落的 probe 脚本 ===')
print(run("head -6 ~/probe_linux_game.sh 2>/dev/null"))

print('\n=== 那份 Slurm 指南 ===')
print(run("head -8 ~/超算队服务器资源管理与Slurm使用指南.md 2>/dev/null"))

print('\n=== 用户项目的最后修改时间（判断活跃度）===')
print(run("cd ~ && for d in bug-survive bug_survive goldminer iw_sim mybit-relay w03-pivot w05; do "
          "[ -d $d ] && printf '%-16s %s\\n' $d \"$(find $d -type f -printf '%T+ %p\\n' 2>/dev/null | sort -r | head -1 | cut -d' ' -f1-2)\"; done"))

c.close()
