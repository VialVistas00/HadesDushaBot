$ErrorActionPreference = "Continue"

$cfgPath = "C:\qq-bridge\config.json"
$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$cfg = $raw | ConvertFrom-Json

$cfg.socialV2 | Add-Member -NotePropertyName agentPreset -NotePropertyValue "hades-qa" -Force
$cfg | Add-Member -NotePropertyName agentPreset -NotePropertyValue "hades-qa" -Force
$cfg | Add-Member -NotePropertyName mode -NotePropertyValue "reserved2" -Force

$json = $cfg | ConvertTo-Json -Depth 12
[System.IO.File]::WriteAllText($cfgPath, $json, [System.Text.UTF8Encoding]::new($false))
Write-Output "written"

$t = (Get-Content $cfgPath -Raw -Encoding UTF8) | ConvertFrom-Json
Write-Output ("  agentPreset=" + $t.agentPreset)
Write-Output ("  socialV2.agentPreset=" + $t.socialV2.agentPreset)
Write-Output ("  mode=" + $t.mode)
Write-Output ("  atMention=" + $t.socialV2.wake.recommendedAtMention)
Write-Output ("  nameMention=" + $t.socialV2.wake.recommendedNameMention)
Write-Output ("  question=" + $t.socialV2.wake.recommendedQuestion)
