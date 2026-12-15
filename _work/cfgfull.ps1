$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\cfgfull.txt"
$lines = @()

$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json

$lines += "=== socialV2.wake 实际值 ==="
$lines += ($cfg.socialV2.wake | ConvertTo-Json -Depth 5)

$lines += ""
$lines += "=== 桥接代码里 defaultWakeConfigV2 的判定 ==="
$lines += "  atMention   = recommendedAtMention   !== false  -> " + ($cfg.socialV2.wake.recommendedAtMention -ne $false)
$lines += "  nameMention = recommendedNameMention !== false  -> " + ($cfg.socialV2.wake.recommendedNameMention -ne $false)
$lines += "  question    = recommendedQuestion    !== false  -> " + ($cfg.socialV2.wake.recommendedQuestion -ne $false)
$lines += "  poke        = recommendedPoke        !== false  -> " + ($cfg.socialV2.wake.recommendedPoke -ne $false)
$lines += "  probability = " + $cfg.socialV2.wake.recommendedProbability
$lines += "  keywords    = " + ($cfg.socialV2.wake.recommendedKeywords -join ",")

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
