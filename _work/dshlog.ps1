$ErrorActionPreference = "Continue"
Write-Output "=== DSH web 完整启动日志 ==="
Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== kb.log（如果服务用了不同日志名）==="
Get-ChildItem "D:\hades-kb\_logs" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name + " " + $_.Length + "B  " + $_.LastWriteTime.ToString("HH:mm:ss")) }
