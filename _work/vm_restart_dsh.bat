@echo off
REM Restart DSH web (port 3080) so the agent preset is re-read.
REM The desktop GUI is left alone; only the CLI web instance is cycled.
setlocal enabledelayedexpansion
chcp 65001 >nul

echo --- current dsh web process ---
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'runtime\\cli\\bin' } | ForEach-Object { Write-Host ('  pid=' + $_.ProcessId) }"

echo --- stopping ---
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'runtime\\cli\\bin' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Host ('  killed ' + $_.ProcessId) }"

timeout /t 4 /nobreak >nul

echo --- starting via scheduled task (survives ssh session) ---
schtasks /delete /tn HadesDshWeb /f >nul 2>&1
schtasks /create /tn HadesDshWeb /tr "cmd /c C:\qq-bridge\start-dshweb.bat" /sc onstart /ru SYSTEM /rl HIGHEST /f
schtasks /run /tn HadesDshWeb

echo --- waiting for port 3080 ---
timeout /t 20 /nobreak >nul

echo --- dshweb.out ---
type C:\qq-bridge\logs\dshweb.out

endlocal
