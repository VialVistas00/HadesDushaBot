# -*- coding: utf-8 -*-
"""虚拟机侧：装 Ollama，用 Modelfile 直接导入 safetensors + LoRA。

Ollama 内部自带 GGUF 转换，不需要我们手工跑 convert 脚本，
绕开 gguf 包与 conversion 脚本的版本地狱。
"""
import os, subprocess, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WORK = r'D:\models'


def sh(cmd, t=900):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 1. 装 Ollama ===')
print(sh('winget install --id Ollama.Ollama --accept-package-agreements '
         '--accept-source-agreements --disable-interactivity 2>&1', t=1500)[-1200:])

print('\n=== 2. ollama 在哪 ===')
print(sh('where ollama 2>nul') or sh('dir "C:\\Users\\HPCT\\AppData\\Local\\Programs\\Ollama\\ollama.exe" 2>nul') or '(没找到)')

print('\n=== 3. 服务状态 ===')
print(sh('powershell -NoProfile -Command "(Get-Process ollama -EA SilentlyContinue | Measure-Object).Count"'))
print(sh('curl -s --max-time 5 http://127.0.0.1:11434/api/version 2>&1') or '(服务未起)')
