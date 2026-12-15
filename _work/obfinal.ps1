$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\ob-final.txt"
$lines = @()

foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*mcp-onebot-safe*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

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
Start-Sleep -Seconds 35

$lines += ""
$lines += "=== DSH 启动日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\dshweb.out" -Encoding UTF8 -ErrorAction SilentlyContinue)

$lines += ""
$lines += "=== bridge 日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 15)

$lines += ""
$lines += "=== MCP 进程 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $lines += ("  " + $_.CommandLine.Substring(0, [Math]::Min(110, $_.CommandLine.Length))) }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
