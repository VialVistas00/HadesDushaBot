$ErrorActionPreference = "Continue"
Write-Output "=== bridge 日志（关键词）==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 12 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 知识库访问记录（kb.err 里的 GET）==="
$kbLog = "D:\hades-kb\_logs\kb.err"
if (Test-Path $kbLog) {
    Get-Content $kbLog -Tail 10 -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }
} else {
    Write-Output "  (日志不存在，尝试其他位置)"
    Get-ChildItem "D:\hades-kb" -Filter "*.err" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_.FullName) }
}
