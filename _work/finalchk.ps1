$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\final.txt"
$lines = @()

$lines += "=== 四个任务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== 端口 ==="
foreach ($p in @(8137,3080,3000,3001)) {
    $c = & netstat -ano | Select-String (":" + $p + "\s+.*LISTENING")
    $lines += ("  " + $p + " = " + $(if($c){"LISTEN"}else{"-"}) )
}

$lines += ""
$lines += "=== 知识库健康 ==="
$lines += ("  " + ((& curl.exe -s --max-time 5 "http://127.0.0.1:8137/health") -join ""))

$lines += ""
$lines += "=== 运行模式与预设 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  mode = " + $cfg.mode)
$lines += ("  socialV2.agentPreset = " + $cfg.socialV2.agentPreset)
$lines += ("  atMention = " + $cfg.socialV2.wake.recommendedAtMention)
$lines += ("  nameMention = " + $cfg.socialV2.wake.recommendedNameMention)
$lines += ("  question = " + $cfg.socialV2.wake.recommendedQuestion)
$lines += ("  proactive = " + $cfg.socialV2.proactive.enabled)

$lines += ""
$lines += "=== MCP 进程 ==="
$m = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*hades_kb_mcp*" }
$lines += ("  mcp_running = " + $(if($m){"yes pid=" + $m.ProcessId}else{"no"}))

# 清理临时
Remove-Item "C:\Users\HPCT\*.py","C:\Users\HPCT\*.txt","C:\Users\HPCT\*.ps1","C:\Users\HPCT\q.json","C:\Users\HPCT\t.json" -Force -ErrorAction SilentlyContinue

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
