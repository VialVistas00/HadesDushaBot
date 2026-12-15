import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def sh(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=60)
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 主机 ===')
print(sh('hostname'))

print('\n=== GPU（虚拟机能不看到 4090）===')
print(sh('nvidia-smi --query-gpu=index,name,memory.total,driver_version --format=csv,noheader'))

print('\n=== 显示适配器（判断是否虚拟显卡）===')
print(sh('powershell -NoProfile -Command "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"'))

print('\n=== 内存 GB ===')
print(sh('powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)"'))

print('\n=== 磁盘 ===')
print(sh('powershell -NoProfile -Command "Get-PSDrive C,D -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + \': free \' + [math]::Round($_.Free/1GB,1) + \' GB\' }"'))

print('\n=== 已装的推理运行时 ===')
for exe in ('ollama', 'llama-server', 'llama-cli', 'python'):
    print(' ', exe, '->', sh('where ' + exe).strip().split('\n')[0] if sh('where ' + exe).strip() else '(无)')

print('\n=== python 包 ===')
print(sh('python -c "import importlib.util as u; [print(m, \'OK\' if u.find_spec(m) else \'-\') for m in (\'torch\',\'transformers\',\'peft\',\'llama_cpp\')]"'))

print('\n=== bot 相关服务端口 ===')
print(sh('netstat -ano | findstr ":3100 :3000 :8137 :8080 :11434"'))

print('\n=== C:\\qq-bridge 内容 ===')
print(sh('dir C:\\qq-bridge /b'))
