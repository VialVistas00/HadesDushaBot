$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\v.txt"
$lines = @()

$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== MCP 进程（应有 2 个）==="
$n = 0
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $n++; $lines += ("  " + $_.CommandLine.Substring(0, [Math]::Min(100, $_.CommandLine.Length))) }
$lines += ("  合计 = " + $n)

$lines += ""
$lines += "=== 行为配置 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  mode = " + $cfg.mode)
$lines += ("  atMention = " + $cfg.socialV2.wake.recommendedAtMention)
$lines += ("  nameMention = " + $cfg.socialV2.wake.recommendedNameMention)
$lines += ("  proactive = " + $cfg.socialV2.proactive.enabled)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
