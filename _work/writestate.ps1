$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\final-state.txt"
$lines = @()

foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += "TASK $t = " + $(if($task){$task.State}else{"missing"})
}
foreach ($p in @(8137,3080,3000,3001)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s")
    $lines += "PORT $p = " + $(if($c){"LISTEN"}else{"-"})
}
$lines += "--- bridge.log ---"
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
if ($b) { $lines += $b | Select-Object -First 12 } else { $lines += "(empty)" }
$lines += "--- tokens ---"
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) { $lines += $tl.Line }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
