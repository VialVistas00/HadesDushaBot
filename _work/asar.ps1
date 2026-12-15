Write-Output "=== 搜 asar 内的 mcp-client ==="
$asar = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\app.asar"
Write-Output ("asar_size=" + [math]::Round((Get-Item $asar).Length/1MB,1) + "MB")
# 用 findstr 在二进制里找
$hit = & findstr /C:"dsh-mcp-client" /M $asar 2>&1
if ($hit) { Write-Output ("  [OK] asar 内含 dsh-mcp-client") } else { Write-Output ("  [--] asar 内未找到") }
Write-Output ("  dsh 版本=" + (& cmd /c "`"C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd`" --version 2>&1" | Select-Object -First 1))
