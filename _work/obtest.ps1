$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\obtest.txt"
$lines = @()

$node = "C:\Program Files\nodejs\node.exe"
$mcp  = "C:\qq-bridge\src\mcp-onebot-safe.js"

$lines += "node_exists = " + (Test-Path $node)
$lines += "mcp_exists = " + (Test-Path $mcp)

# 手动握手，看它能否列出工具
$reqs = @(
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}',
  '{"jsonrpc":"2.0","method":"notifications/initialized"}',
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
)
$inFile = "C:\Users\HPCT\ob.jsonl"
$reqs | Set-Content $inFile -Encoding ASCII

$env:ONEBOT_WS_URL = "ws://127.0.0.1:3001/"
$env:ONEBOT_HTTP_URL = "http://127.0.0.1:3000"
$env:ONEBOT_ACCESS_TOKEN = "REDACTED_PLACEHOLDER"
$env:ONEBOT_MESSAGE_FORMAT = "array"
$env:QQ_BRIDGE_DIR = "C:\qq-bridge"

$job = Start-Job -ScriptBlock {
    param($node, $mcp, $inFile)
    Get-Content $inFile | & $node $mcp 2>&1
} -ArgumentList $node, $mcp, $inFile

$job | Wait-Job -Timeout 30 | Out-Null
$res = Receive-Job $job -ErrorAction SilentlyContinue
Stop-Job $job -ErrorAction SilentlyContinue
Remove-Job $job -Force -ErrorAction SilentlyContinue

foreach ($line in $res) {
    if ($line -match '"id":2') {
        try {
            $j = $line | ConvertFrom-Json
            if ($j.result.tools) {
                $lines += "工具数 = " + $j.result.tools.Count
                foreach ($t in $j.result.tools) { $lines += ("  - " + $t.name) }
            }
        } catch {
            $lines += "解析失败: " + $line.Substring(0, [Math]::Min(200, $line.Length))
        }
    }
}
if (-not ($res -match '"id":2')) {
    $lines += "未拿到 tools/list 响应，原始输出:"
    $lines += ($res | Select-Object -First 8)
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
