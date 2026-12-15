$ErrorActionPreference = "Continue"

$cfgPath = "C:\qq-bridge\config.json"
$bak = $cfgPath + ".bak-social-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $cfgPath $bak -Force
Write-Output ("backup=" + $bak)

$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$cfg = $raw | ConvertFrom-Json

# 核心：启用 socialV2 并只保留 @ 唤醒；关闭关键词/提问/戳一戳/名字/概率唤醒
$socialV2 = [ordered]@{
    enabled = $true
    wake = [ordered]@{
        defaultMode = "diving"
        preSleepWaitEnabled = $false
        recommendedDefaultInfinite = $true
        # 只允许「被 @」唤醒
        recommendedAtMention = $true
        recommendedNameMention = $false
        recommendedQuestion = $false
        recommendedPoke = $false
        recommendedProbability = 0
        recommendedKeywords = @()
        # 冷却与限流
        batchWindowMs = 3000
        maxWakePerMinute = 2
        maxWakePerHour = 30
        noActionLimit = 2
    }
    send = [ordered]@{
        burstEnabled = $false
        maxSendPerMinute = 3
        maxSendPerHour = 60
        maxMessageChars = 900
        maxGapMs = 5000
        gapBaseMs = 300
        gapPerCharMs = 5
    }
    proactive = [ordered]@{
        enabled = $false
    }
    sticker = [ordered]@{
        enabled = $false
    }
    media = [ordered]@{
        enabled = $false
    }
    voice = [ordered]@{
        enabled = $false
    }
}

$cfg | Add-Member -NotePropertyName socialV2 -NotePropertyValue $socialV2 -Force

# agentPreset 保持 hades-qa
$cfg.agentPreset = "hades-qa"

$json = $cfg | ConvertTo-Json -Depth 12
Set-Content -Path $cfgPath -Value $json -Encoding UTF8
Write-Output "config_written"

$test = Get-Content $cfgPath -Raw | ConvertFrom-Json
Write-Output ("  socialV2.enabled=" + $test.socialV2.enabled)
Write-Output ("  atMention=" + $test.socialV2.wake.recommendedAtMention)
Write-Output ("  nameMention=" + $test.socialV2.wake.recommendedNameMention)
Write-Output ("  question=" + $test.socialV2.wake.recommendedQuestion)
Write-Output ("  poke=" + $test.socialV2.wake.recommendedPoke)
Write-Output ("  probability=" + $test.socialV2.wake.recommendedProbability)
Write-Output ("  proactive=" + $test.socialV2.proactive.enabled)
Write-Output ("  preset=" + $test.agentPreset)
Write-Output ("  groups=" + ($test.allow.groups -join ","))
