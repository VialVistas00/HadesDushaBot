$ErrorActionPreference = "Continue"

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$bak = $patch + ".bak-env-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $patch $bak -Force
Write-Output ("backup=" + $bak)

$lines = Get-Content $patch -Encoding UTF8
$out = New-Object System.Collections.Generic.List[string]
$done = $false

foreach ($line in $lines) {
    $out.Add($line)
    if (-not $done -and $line -match "^\s*- 'D:\\hades-kb\\tools\\hades_kb_mcp\.py'\s*$") {
        # 在 args 之后插入 env 段（缩进与 args 同级）
        $indent = "        "
        $out.Add($indent + "env:")
        $out.Add($indent + "  HADES_KB_API: 'http://127.0.0.1:8137'")
        $out.Add($indent + "  HADES_KB_TOKEN: 'REDACTED_PLACEHOLDER'")
        $out.Add($indent + "  HADES_KB_DIR: 'D:\hades-kb'")
        $out.Add($indent + "  PYTHONIOENCODING: 'utf-8'")
        $done = $true
    }
}

if ($done) {
    [System.IO.File]::WriteAllLines($patch, $out, [System.Text.UTF8Encoding]::new($false))
    Write-Output "env_added"
} else {
    Write-Output "NOT_FOUND"
}

Write-Output ""
Write-Output "=== 确认 ==="
Select-String -Path $patch -Pattern "mcp-hades-kb" -Context 0,15 | ForEach-Object { $_.ToString() }
