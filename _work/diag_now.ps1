$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\diag-now.txt"
$lines = @()

$lines += "=== 1. 四个任务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== 2. 端口 ==="
foreach ($p in @(8137,3080,3000,3001,3100)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s+.*LISTENING")
    $lines += ("  " + $p + " = " + $(if($c){"LISTEN"}else{"-"}))
}

$lines += ""
$lines += "=== 3. bridge 日志（最近 30 行）==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 30
if ($b) { $lines += $b } else { $lines += "(空)" }

$lines += ""
$lines += "=== 4. 当前模式 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  mode = " + $cfg.mode)
$lines += ("  socialV2.enabled = " + $cfg.socialV2.enabled)
$lines += ("  socialV2.agentPreset = " + $cfg.socialV2.agentPreset)
$lines += ("  atMention = " + $cfg.socialV2.wake.recommendedAtMention)
$lines += ("  allow.groups = " + ($cfg.allow.groups -join ","))
$lines += ("  allow.private = " + ($cfg.allow.private -join ","))
$lines += ("  allowAllWhenEmpty = " + $cfg.allowAllWhenEmpty)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
