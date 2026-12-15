$ErrorActionPreference = "Continue"

# 直接验证 MCP 服务器能否被 DSH 的 mcp-client 正常拉起来并返回工具
# 用 mcp-client 包自己的方式做一次握手
$py = "C:\Users\HPCT\tools\python\python.exe"
$mcp = "D:\hades-kb\tools\hades_kb_mcp.py"

$reqs = @(
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}',
    '{"jsonrpc":"2.0","method":"notifications/initialized"}',
    '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
)
$inputFile = "C:\Users\HPCT\mcp_handshake.jsonl"
$reqs | Set-Content $inputFile -Encoding ASCII

Write-Output "=== 握手测试 ==="
$out = Get-Content $inputFile | & $py $mcp 2>&1
foreach ($line in $out) {
    if ($line -match '"id":2') {
        $j = $line | ConvertFrom-Json -ErrorAction SilentlyContinue
        if ($j.result.tools) {
            Write-Output ("  工具数: " + $j.result.tools.Count)
            foreach ($t in $j.result.tools) { Write-Output ("    - " + $t.name) }
        }
    }
}

Write-Output ""
Write-Output "=== 检查 mcp-client 包版本 ==="
$pkg = "C:\Users\HPCT\.dsh\profiles\node_modules\@deepseek-ai\dsh-mcp-client\package.json"
if (Test-Path $pkg) {
    $j = Get-Content $pkg -Raw | ConvertFrom-Json
    Write-Output ("  name=" + $j.name + " version=" + $j.version)
}
