# -*- coding: utf-8 -*-
"""虚拟机侧：评估独立 venv 的可行性（不动现有 HadesKB 环境）。"""
import subprocess, sys, os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def sh(cmd, t=120):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 机器上所有 python ===')
print(sh('where python; where py 2>nul'))
print(sh('py -0p 2>nul'))

print('\n=== 现有 python 环境里 torch 到底是什么 ===')
print(sh(r'C:\Users\HPCT\tools\python\python.exe -c "'
         'import torch,sys;'
         'print(\'exe\', sys.executable);'
         'print(\'ver\', torch.__version__);'
         'print(\'built cuda\', torch.version.cuda);'
         'print(\'is_avail\', torch.cuda.is_available())"'))

print('\n=== 到 pypi（浙大镜像）的下载速度测试 ===')
print(sh('curl -s -o NUL -w "zju: %{http_code} %{speed_download} B/s" --max-time 20 '
         'https://mirrors.zju.edu.cn/pypi/web/simple/torch/'))
print(sh('curl -s -o NUL -w "\npypi: %{http_code} %{speed_download} B/s" --max-time 20 '
         'https://pypi.org/simple/torch/'))

print('\n=== 现有 HadesKB 服务（不能动）===')
print(sh('netstat -ano | findstr ":8137"'))
print(sh('powershell -NoProfile -Command "Get-Process python -ErrorAction SilentlyContinue | Select-Object Id,@{n=\'MB\';e={[math]::Round($_.WorkingSet64/1MB)}} | Format-Table -AutoSize"'))

print('\n=== 磁盘 D ===')
print(sh('powershell -NoProfile -Command "Get-PSDrive C,D | ForEach-Object { $_.Name + \': free \' + [math]::Round($_.Free/1GB,1) + \' GB\' }"'))
