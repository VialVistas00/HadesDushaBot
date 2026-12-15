@echo off
REM Cycle DSH web (3080) + qq-bridge so the agent preset is re-read.
setlocal
chcp 65001 >nul

echo === 1. stop dsh web ===
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'runtime\\cli\\bin' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Host ('  killed ' + $_.ProcessId) }"
timeout /t 4 /nobreak >nul

echo === 2. start dsh web (scheduled task) ===
schtasks /delete /tn HadesDshWeb /f >nul 2>&1
schtasks /create /tn HadesDshWeb /tr "cmd /c C:\qq-bridge\start-dshweb.bat" /sc onstart /ru SYSTEM /rl HIGHEST /f >nul
schtasks /run /tn HadesDshWeb >nul
timeout /t 22 /nobreak >nul

echo === 3. dshweb.out ===
type C:\qq-bridge\logs\dshweb.out

echo === 4. stop bridge (its start.bat loop restarts it in 5s) ===
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -match 'src\\\\bridge.js' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Host ('  killed bridge ' + $_.ProcessId) }"
timeout /t 25 /nobreak >nul

echo === 5. bridge processes now ===
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -match 'src\\\\bridge.js' } | ForEach-Object { Write-Host ('  running pid=' + $_.ProcessId) }"

echo === 6. bridge.out tail ===
powershell -NoProfile -Command "Get-Content C:\qq-bridge\logs\bridge.out -Tail 12"

endlocal
