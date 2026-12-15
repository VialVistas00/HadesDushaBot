$ErrorActionPreference = "Continue"

# 清空知识库日志，便于判断后续是否被调用
Remove-Item "D:\hades-kb\_logs\kb.err" -Force -ErrorAction SilentlyContinue
Restart-ScheduledTask -TaskName "HadesKB" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 6

# 记录当前时间
$mark = Get-Date
Write-Output ("mark=" + $mark.ToString("HH:mm:ss"))
Write-Output ("kb_health=" + ((& curl.exe -s --max-time 5 "http://127.0.0.1:8137/health") -join ""))
