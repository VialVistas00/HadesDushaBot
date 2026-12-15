# -*- coding: utf-8 -*-
"""用 schtasks 在虚拟机上跑转换（真正脱离 SSH 会话）。"""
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


# 一个只做 schtasks 的小批处理，避免 SSH 引号地狱
setup = '''@echo off
schtasks /create /tn HadesConvert /tr "C:\\Users\\HPCT\\tmp_convert.bat" /sc once /st 23:58 /f > C:\\Users\\HPCT\\task.log 2>&1
schtasks /run /tn HadesConvert >> C:\\Users\\HPCT\\task.log 2>&1
timeout /t 3 >nul
schtasks /query /tn HadesConvert /fo LIST >> C:\\Users\\HPCT\\task.log 2>&1
'''
sftp = VM.open_sftp()
with sftp.open('C:/Users/HPCT/run_task.bat', 'w') as f:
    f.write(setup)
sftp.close()
print('run_task.bat 已写入')

print('执行:', vrun('C:\\Users\\HPCT\\run_task.bat 2>&1') or 'ok')

time.sleep(20)
print('\n=== task.log ===')
print(vrun('type C:\\Users\\HPCT\\task.log 2>nul')[:900] or '(空)')

print('\n=== 转换是否在跑 ===')
print('python:', vrun('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*convert_hf*\' } | Measure-Object).Count"'))
print('f16:', vrun('powershell -NoProfile -Command "if(Test-Path D:\\models\\gguf\\base-f16.gguf){[math]::Round((Get-Item D:\\models\\gguf\\base-f16.gguf).Length/1MB,0).ToString()+\' MB\'}else{\'还没\'}"'))
print('日志:', vrun('type D:\\models\\gguf\\f16.log 2>nul')[:800] or '(空)')
VM.close()
