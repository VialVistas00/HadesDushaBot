$ErrorActionPreference = "Continue"
$cfgPath = "C:\qq-bridge\config.json"

$cfg = [ordered]@{
    dsh = [ordered]@{
        baseUrl = "http://127.0.0.1:3080"
        provider = "deepseek-official"
        model = "deepseek-v4.1-flash-1017"
        reasoningEffort = "off"
        authToken = "REDACTED_PLACEHOLDER"
        authHeader = "authorization"
        authPrefix = "Bearer"
        allowRemote = $false
        autoDiscoverPort = $false
    }
    role = [ordered]@{ maxInjectChars = 8000; injectEveryNWakes = 4; injectDedupeWindowMs = 8000 }
    onebot = [ordered]@{
        wsUrl = "ws://127.0.0.1:3001/"
        httpUrl = "http://127.0.0.1:3000"
        accessToken = ""
        followDiscoveredEndpoint = $true
        silenceWarnMs = 600000
        launcherPath = ""
        homeDir = ""
        provider = "neronet"
        wsAccessToken = "REDACTED_PLACEHOLDER"
        httpAccessToken = "REDACTED_PLACEHOLDER"
    }
    ownerQQ = 2733450423
    sessionCwd = "C:\qq-bridge\workspace"
    agentPreset = "hades-qa"
    workspaceTitle = "Hades 资料问答"
    allow = [ordered]@{ private = @(2733450423); groups = @(433850751, 958971920) }
    deny = [ordered]@{ private = @(); groups = @() }
    ignore = [ordered]@{ sendQQ = @() }
    allowAllWhenEmpty = $false
    ackMessage = ""
    sendDelayMs = 300
    questionTimeoutMs = 300000
    consolePort = 3100
    consoleToken = ""
    security = [ordered]@{ interceptNotify = $true }
}

$json = $cfg | ConvertTo-Json -Depth 10
Set-Content -Path $cfgPath -Value $json -Encoding UTF8
Write-Output "config_written"
Write-Output ("size=" + (Get-Item $cfgPath).Length)

# 验证 JSON 合法
try {
    $test = Get-Content $cfgPath -Raw | ConvertFrom-Json
    Write-Output ("json_ok preset=" + $test.agentPreset + " groups=" + ($test.allow.groups -join ","))
} catch {
    Write-Output ("json_bad=" + $_.Exception.Message)
}
