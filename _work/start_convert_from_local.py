# -*- coding: utf-8 -*-
"""从本机发起：在虚拟机上后台启动 GGUF 转换（用 cmd start /b，脱离 SSH 会话）。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

VM = paramiko.SSHClient()
VM.set_missing_host_key_policy(paramiko.AutoAddPolicy())
VM.connect('192.168.122.129', port=22, username='HPCT',
           key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
           timeout=20, allow_agent=False, look_for_keys=False)


def vrun(cmd, t=120):
    _, o, e = VM.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


PY = r'C:\Users\HPCT\tools\python\python.exe'
WORK = r'D:\models\gguf'
MODEL = r'D:\models\Qwen2.5-7B-Instruct'

# 生成一个批处理，用 start /b 启动（脱离 SSH）
bat = r'''@echo off
chcp 65001 >nul 2>&1
cd /d D:\models\gguf
"C:\Users\HPCT\tools\python\python.exe" convert_hf_to_gguf.py "D:\models\Qwen2.5-7B-Instruct" --outfile "D:\models\gguf\base-f16.gguf" --outtype f16 > D:\models\gguf\f16.log 2>&1
echo RC=%errorlevel% >> D:\models\gguf\f16.log
"C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-quantize.exe" "D:\models\gguf\base-f16.gguf" "D:\models\gguf\base-q4km.gguf" Q4_K_M >> D:\models\gguf\f16.log 2>&1
echo QRC=%errorlevel% >> D:\models\gguf\f16.log
"C:\Users\HPCT\tools\python\python.exe" convert_lora_to_gguf.py "D:\models\hades-lora-v3" --base "D:\models\Qwen2.5-7B-Instruct" --outfile "D:\models\gguf\hades-lora-f16.gguf" >> D:\models\gguf\f16.log 2>&1
echo LRC=%errorlevel% >> D:\models\gguf\f16.log
echo ALLDONE >> D:\models\gguf\f16.log
'''

sftp = VM.open_sftp()
with sftp.open('/HPCT_C/tmp_convert.bat'.replace('/HPCT_C', 'C:/Users/HPCT'), 'w') as f:
    f.write(bat)
sftp.close()
print('批处理已写入 C:\\Users\\HPCT\\tmp_convert.bat')

# 用 cmd start /b 脱离会话
r = vrun('cmd /c "start /b "" C:\\Users\\HPCT\\tmp_convert.bat" 2>&1')
print('启动:', r or 'ok')

time.sleep(25)
print('\n=== 25 秒后检查 ===')
print('进程:', vrun('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*convert_hf*\' }).ProcessId"') or '(无)')
print('f16 文件:', vrun('powershell -NoProfile -Command "if(Test-Path D:\\models\\gguf\\base-f16.gguf){[math]::Round((Get-Item D:\\models\\gguf\\base-f16.gguf).Length/1MB,0).ToString()+\' MB\'}else{\'还没开始\'}"'))
print('日志:', vrun('type D:\\models\\gguf\\f16.log 2>nul')[:600] or '(空)')
VM.close()
