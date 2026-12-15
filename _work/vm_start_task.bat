@echo off
REM 用计划任务托管 hades-kb 服务：脱离 SSH 会话，开机自启，会话断开不受影响
setlocal

set PY=C:\Users\HPCT\tools\python\python.exe
set KB=D:\hades-kb
set TASK=HadesKB

echo --- remove existing task ---
schtasks /delete /tn "%TASK%" /f >nul 2>&1

echo --- create task ---
schtasks /create /tn "%TASK%" /tr "\"%PY%\" -u \"%KB%\hades_kb_server.py\" --host 0.0.0.0 --port 8137 --token vmdev" /sc onstart /ru SYSTEM /rl HIGHEST /f
if errorlevel 1 (
  echo [WARN] onstart/SYSTEM failed, trying /sc once
  schtasks /create /tn "%TASK%" /tr "\"%PY%\" -u \"%KB%\hades_kb_server.py\" --host 0.0.0.0 --port 8137 --token vmdev" /sc once /st 00:00 /ru SYSTEM /rl HIGHEST /f
)

echo --- run now ---
schtasks /run /tn "%TASK%"

echo --- wait ---
timeout /t 8 /nobreak >nul

echo --- port check ---
netstat -ano | findstr ":8137" | findstr LISTENING

echo --- health ---
"%PY%" -c "import urllib.request,json;print(urllib.request.urlopen('http://127.0.0.1:8137/health',timeout=5).read().decode())" 2>nul
if errorlevel 1 echo [FAIL] health check failed

endlocal
