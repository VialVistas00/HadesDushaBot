# -*- coding: utf-8 -*-
"""用 schtasks 启动完整转换链，然后轮询。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

VM = paramiko.SSHClient()
VM.set_missing_host_key_policy(paramiko.AutoAddPolicy())
VM.connect('192.168.122.129', port=22, username='HPCT',
           key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
           timeout=20, allow_agent=False, look_for_keys=False)


def vrun(cmd, t=180):
    _, o, e = VM.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


BAT = r'''@echo off
chcp 65001 >nul 2>&1
cd /d D:\models\gguf
del /q D:\models\gguf\f16.log 2>nul
echo === start === > D:\models\gguf\f16.log
"C:\Users\HPCT\tools\python\python.exe" convert_hf_to_gguf.py "D:\models\Qwen2.5-7B-Instruct" --outfile "D:\models\gguf\base-f16.gguf" --outtype f16 >> D:\models\gguf\f16.log 2>&1
echo F16_RC=%errorlevel% >> D:\models\gguf\f16.log
"C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-quantize.exe" "D:\models\gguf\base-f16.gguf" "D:\models\gguf\base-q4km.gguf" Q4_K_M >> D:\models\gguf\f16.log 2>&1
echo Q4_RC=%errorlevel% >> D:\models\gguf\f16.log
"C:\Users\HPCT\tools\python\python.exe" convert_lora_to_gguf.py "D:\models\hades-lora-v3" --base "D:\models\Qwen2.5-7B-Instruct" --outfile "D:\models\gguf\hades-lora-f16.gguf" >> D:\models\gguf\f16.log 2>&1
echo LORA_RC=%errorlevel% >> D:\models\gguf\f16.log
echo ALLDONE >> D:\models\gguf\f16.log
'''

sftp = VM.open_sftp()
with sftp.open('C:/Users/HPCT/tmp_convert.bat', 'w') as f:
    f.write(BAT)
sftp.close()
print('转换脚本已更新')

# 删旧任务重建（确保执行最新脚本）
vrun('schtasks /delete /tn HadesConvert /f 2>nul')
vrun('schtasks /create /tn HadesConvert /tr "C:\\Users\\HPCT\\tmp_convert.bat" /sc once /st 23:58 /f')
print('任务:', vrun('schtasks /run /tn HadesConvert 2>&1'))

for i in range(40):
    time.sleep(45)
    log = vrun('powershell -NoProfile -Command "if(Test-Path D:\\models\\gguf\\f16.log){ (Get-Content D:\\models\\gguf\\f16.log -Tail 3) -join \' | \' }else{\'(无日志)\'}"')
    f16 = vrun('powershell -NoProfile -Command "if(Test-Path D:\\models\\gguf\\base-f16.gguf){[math]::Round((Get-Item D:\\models\\gguf\\base-f16.gguf).Length/1MB,0)}else{0}"')
    q4 = vrun('powershell -NoProfile -Command "if(Test-Path D:\\models\\gguf\\base-q4km.gguf){[math]::Round((Get-Item D:\\models\\gguf\\base-q4km.gguf).Length/1MB,0)}else{0}"')
    print('[%2dm] f16=%sMB q4=%sMB | %s' % ((i + 1) * 45 // 60, f16.strip(), q4.strip(), log[:110]))
    if 'ALLDONE' in log:
        print('\n=== 完成 ===')
        break

print('\n=== 最终日志 ===')
print(vrun('type D:\\models\\gguf\\f16.log 2>nul')[-2000:])
print('\n=== gguf 产物 ===')
print(vrun('dir D:\\models\\gguf\\*.gguf 2>nul') or '(无)')
VM.close()
