$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\mcpcfg-schema.txt"

$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

# 导出配置 schema，找 mcp-client 的字段定义
& cmd /c "`"$cli`" --dump-config-schema > `"$out`" 2>&1"

if (Test-Path $out) {
    $c = Get-Content $out -Raw -Encoding UTF8
    Write-Output ("schema_len=" + $c.Length)

    # 找 mcp 相关
    $idx = $c.IndexOf("mcp-client")
    if ($idx -ge 0) {
        $start = [Math]::Max(0, $idx - 500)
        $len = [Math]::Min(3000, $c.Length - $start)
        Write-Output "=== mcp-client schema 片段 ==="
        Write-Output $c.Substring($start, $len)
    } else {
        Write-Output "=== 未找到 mcp-client，搜索 transport ==="
        $i2 = $c.IndexOf("transport")
        if ($i2 -ge 0) { Write-Output $c.Substring([Math]::Max(0, $i2 - 800), [Math]::Min(2000, $c.Length - $i2 + 800)) }
    }
}
