$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\src\bridge.js"
$bak = $p + ".bak-wakelock-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8

# 根据日志：模型把 nameMention/question 打开导致乱插话。
# 在 pickWakeTriggersV2 里强制覆盖，只允许 atMention。
$marker = "function pickWakeTriggersV2(source, fallback = {}) {"
if ($c.Contains($marker)) {
    Write-Output "found_pickWakeTriggersV2"
} else {
    Write-Output "marker_not_found"
}

# 直接看这个函数的内容
$lines = Get-Content $p -Encoding UTF8
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match "function pickWakeTriggersV2") {
        Write-Output ("=== L" + ($i+1) + " 起 40 行 ===")
        for ($j = $i; $j -lt [Math]::Min($i + 40, $lines.Count); $j++) {
            Write-Output ("  " + ($j+1) + ": " + $lines[$j])
        }
        break
    }
}
