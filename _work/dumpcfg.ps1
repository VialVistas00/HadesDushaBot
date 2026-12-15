$ErrorActionPreference = "Continue"

$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

$outFile = "C:\Users\HPCT\dumpcfg.txt"
& cmd /c "`"$cli`" --profile web --dump-config > `"$outFile`" 2>&1"

if (Test-Path $outFile) {
    $c = Get-Content $outFile -Raw -Encoding UTF8
    Write-Output ("dump_size=" + $c.Length)

    Write-Output ""
    Write-Output "=== 是否含 mcp-hades-kb ==="
    if ($c -match "mcp-hades-kb") { Write-Output "  [OK] 存在" } else { Write-Output "  [缺失]" }

    Write-Output "=== 是否含 hades-qa ==="
    if ($c -match "hades-qa") { Write-Output "  [OK] 存在" } else { Write-Output "  [缺失]" }

    Write-Output "=== 是否含 qq-tool-restrict ==="
    if ($c -match "qq-tool-restrict") { Write-Output "  [OK] 存在" } else { Write-Output "  [缺失]" }

    Write-Output ""
    Write-Output "=== 前 40 行 ==="
    ($c -split "`n") | Select-Object -First 40 | ForEach-Object { Write-Output ("  " + $_) }
} else {
    Write-Output "dump 失败"
}
