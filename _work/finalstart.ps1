$ErrorActionPreference = "Continue"

# 重启 DshWeb + QqBridge，让 clean 版生效
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 40
$tokLine = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tokLine) {
    $m = [regex]::Match($tokLine.Line, "token=(\S+)")
    if ($m.Success) {
        $newTok = $m.Groups[1].Value
        $cfgPath = "C:\qq-bridge\config.json"
        $c = Get-Content $cfgPath -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $newTok + '"')
        Set-Content -Path $cfgPath -Value $c -Encoding UTF8
        Write-Output "token_updated"
    }
}

Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 35

Write-Output ""
Write-Output "=== 最终状态 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    Write-Output ("  " + $t + " : " + $(if($task){$task.State}else{"无"}))
}
Write-Output "--- 端口 ---"
foreach ($p in @(8137,3080,3000,3001)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s")
    Write-Output ("  " + $p + " " + $(if($c){"LISTEN"}else{"-"}))
}
Write-Output "--- bridge 关键行 ---"
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 12 | ForEach-Object { Write-Output ("  " + $_) }
