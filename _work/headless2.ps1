$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\headless-web.txt"

$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

# 用 web profile 跑 headless（web profile 里挂了 mcp-hades-kb）
$prompt = "列出你当前可用的所有工具名称的前缀，特别是是否包含 mcp__hades-kb__。只回答工具名，不要做别的。"

& cmd /c "`"$cli`" --profile web headless `"$prompt`" > `"$out`" 2>&1"

if (Test-Path $out) {
    $c = Get-Content $out -Raw -Encoding UTF8
    Write-Output ("web_out_len=" + $c.Length)
} else {
    Write-Output "no output"
}
