$ErrorActionPreference = "Continue"

# 在 tool-restrict 里加一行诊断：把 knownGlobalTools 的完整清单打印出来
$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$bak = $f + ".bak-diag-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $f $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $f -Raw -Encoding UTF8

# 在 restrictGlobalTools 里打印 known 清单
$old = @'
  const known = knownGlobalTools(tools)
  if (known) {
    result.mode = 'inventory'
'@

$new = @'
  const known = knownGlobalTools(tools)
  if (known) {
    result.mode = 'inventory'
    try {
      const names = [...known].sort()
      const mcpNames = names.filter((n) => String(n).startsWith('mcp__'))
      writeDiagnostics([`${new Date().toISOString()} INVENTORY total=${names.length} mcp=${mcpNames.length} :: ${mcpNames.join(',') || '(none)'}`])
      writeDiagnostics([`${new Date().toISOString()} INVENTORY_ALL :: ${names.join(',')}`])
    } catch (e) {
      writeDiagnostics([`${new Date().toISOString()} INVENTORY_ERR ${String(e?.message ?? e)}`])
    }
'@

if ($c.Contains($old)) {
    $c = $c.Replace($old, $new)
    Set-Content -Path $f -Value $c -Encoding UTF8
    Write-Output "diag_patched"
} else {
    Write-Output "pattern_not_found"
}

& node --check $f 2>&1 | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_) }
if ($LASTEXITCODE -eq 0) { Write-Output "  SYNTAX_OK" }
