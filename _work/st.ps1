$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\st.txt"
$lines = @()

foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
foreach ($p in @(8137,3080,3000,3001)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s.*LISTENING")
    $lines += ("  port " + $p + " = " + $(if($c){"LISTEN"}else{"-"}))
}
$lines += ""
$lines += "=== 最近活动（看有没有在正常回答）==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Tail 15 -ErrorAction SilentlyContinue
$lines += $act

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
