$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\env-test.txt"
$lines = @()

# 重启 DshWeb（MCP env 变化需要重启 DSH 才生效）
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Remove-Item "D:\hades-kb\_logs\kb.err" -Force -ErrorAction SilentlyContinue

Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 45
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $m = [regex]::Match($tl.Line, "token=(\S+)")
    if ($m.Success) {
        $c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $c, [System.Text.UTF8Encoding]::new($false))
        $lines += "token_updated"
    }
}

Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 30

# 立即测试 MCP 能否访问知识库：直接跑 MCP 握手 + 一次 search
$lines += ""
$lines += "=== MCP 进程环境变量 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $lines += ("  mcp pid=" + $_.ProcessId) }

$lines += ""
$lines += "=== 知识库日志 ==="
$kb = Get-Content "D:\hades-kb\_logs\kb.err" -Tail 10 -ErrorAction SilentlyContinue
if ($kb) { $lines += $kb } else { $lines += "(暂无访问)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
