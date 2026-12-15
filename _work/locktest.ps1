$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\locktest.txt"
$lines = @()

foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 4
Remove-Item "C:\qq-bridge\logs\dshweb.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 45
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $m = [regex]::Match($tl.Line, "token=(\S+)")
    if ($m.Success) {
        $c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $c, [System.Text.UTF8Encoding]::new($false))
    }
}
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 40

$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== 实机测试：尝试把 nameMention/question 打开 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$tok = $cfg.authToken
$body = @{
    key = "group:433850751"
    mode = "active"
    triggers = @{
        atMention = $false
        nameMention = $true
        question = $true
        anyMessage = $true
    }
    token = $tok
} | ConvertTo-Json -Depth 6

try {
    $r = Invoke-RestMethod -Uri "http://127.0.0.1:3100/api/wake-config" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 15
    $lines += ($r | ConvertTo-Json -Depth 8)
} catch {
    $lines += ("  调用失败: " + $_.Exception.Message)
    # 试另一个端口
    try {
        $r2 = Invoke-RestMethod -Uri "http://127.0.0.1:3100/api/social/wake" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 15
        $lines += ($r2 | ConvertTo-Json -Depth 8)
    } catch { $lines += ("  备用路径也失败: " + $_.Exception.Message) }
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
