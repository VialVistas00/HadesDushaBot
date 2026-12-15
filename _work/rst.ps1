$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\restart-result.txt"
$lines = @()

foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3

Remove-Item "C:\qq-bridge\logs\dshweb.out","C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue

Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 40
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $m = [regex]::Match($tl.Line, "token=(\S+)")
    if ($m.Success) {
        $c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        Set-Content "C:\qq-bridge\config.json" -Value $c -Encoding UTF8
        $lines += "token_updated"
    }
}

Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 35

$lines += ""
$lines += "=== bridge 日志 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 20
if ($b) { $lines += $b } else { $lines += "(空)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
