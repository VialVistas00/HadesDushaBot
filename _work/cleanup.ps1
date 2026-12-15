$ErrorActionPreference = "Continue"

# 找最新备份并恢复
$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$bak = Get-ChildItem "C:\qq-bridge\plugins\qq-agent-presets" -Filter "qq-tool-restrict.mjs.bak-diag-*" -ErrorAction SilentlyContinue |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($bak) {
    Copy-Item $bak.FullName $f -Force
    Write-Output ("restored_from=" + $bak.Name)
    # 同步到 profile
    Copy-Item $f "C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\qq-tool-restrict.mjs" -Force
    Write-Output "synced"
}

# 验证诊断已移除
$c = Get-Content $f -Raw -Encoding UTF8
if ($c -match "INVENTORY total=") { Write-Output "  [警告] 诊断仍在" } else { Write-Output "  [OK] 诊断已移除" }

& node --check $f 2>&1 | Select-Object -First 2 | ForEach-Object { Write-Output ("  " + $_) }
if ($LASTEXITCODE -eq 0) { Write-Output "  SYNTAX_OK" }

# 清理临时文件
Remove-Item "C:\Users\HPCT\dumpcfg.txt","C:\Users\HPCT\mcp_handshake.jsonl","C:\Users\HPCT\mcptest.jsonl","C:\Users\HPCT\q.json","C:\Users\HPCT\t.json" -Force -ErrorAction SilentlyContinue
Write-Output "  temp_cleaned"
