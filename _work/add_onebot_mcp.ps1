$ErrorActionPreference = "Continue"

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$bak = $patch + ".bak-onebot-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $patch $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $patch -Raw -Encoding UTF8

# 移除旧的 onebot 块（幂等）
$pat = "(?s)\r?\n# === mcp-onebot BEGIN ===.*?# === mcp-onebot END ===\r?\n"
$c = [regex]::Replace($c, $pat, "`r`n")

# 在 hades-kb MCP 块之前插入 onebot MCP 块
$anchor = "# === hades-kb MCP BEGIN ==="
$onebotBlock = @"
# === mcp-onebot BEGIN ===
- insert:
    - id: mcp-onebot
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: onebot
        transport: stdio
        command: 'C:\Program Files\nodejs\node.exe'
        args:
          - 'C:\qq-bridge\src\mcp-onebot-safe.js'
        env:
          ONEBOT_WS_URL: 'ws://127.0.0.1:3001/'
          ONEBOT_HTTP_URL: 'http://127.0.0.1:3000'
          ONEBOT_ACCESS_TOKEN: 'REDACTED_PLACEHOLDER'
          ONEBOT_MESSAGE_FORMAT: 'array'
          QQ_BRIDGE_DIR: 'C:\qq-bridge'
        toolCallTimeoutMs: 60000
# === mcp-onebot END ===

"@

if ($c.Contains($anchor)) {
    $c = $c.Replace($anchor, $onebotBlock + $anchor)
    [System.IO.File]::WriteAllText($patch, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "onebot_inserted"
} else {
    Write-Output "ANCHOR_NOT_FOUND"
}

Write-Output ""
Write-Output "=== 确认 ==="
Select-String -Path $patch -Pattern "mcp-onebot|mcp-hades-kb" | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }
