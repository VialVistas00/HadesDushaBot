$ErrorActionPreference = "Continue"
$patchPath = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$presetPkg = "C:\qq-bridge\plugins\qq-agent-presets\presets\hades-qa.patch.yml"

# 备份
$bak = $patchPath + ".bak-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $patchPath $bak -Force
Write-Output ("backup=" + $bak)

$orig = Get-Content $patchPath -Raw -Encoding UTF8

# 移除旧块（幂等）
$pattern = "(?s)\r?\n# === hades-kb MCP BEGIN ===.*?# === hades-kb MCP END ===\r?\n"
$orig = [regex]::Replace($orig, $pattern, "`r`n")
$pattern2 = "(?s)\r?\n# === hades-qa preset BEGIN ===.*?# === hades-qa preset END ===\r?\n"
$orig = [regex]::Replace($orig, $pattern2, "`r`n")

# MCP 块
$mcpBlock = @"

# === hades-kb MCP BEGIN ===
- insert:
    - id: mcp-hades-kb
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: hades-kb
        transport: stdio
        command: 'C:\Users\HPCT\tools\python\python.exe'
        args:
          - 'D:\hades-kb\tools\hades_kb_mcp.py'
        toolCallTimeoutMs: 60000
# === hades-kb MCP END ===
"@

# preset 块（从文件读）
$presetYaml = Get-Content $presetPkg -Raw -Encoding UTF8
$presetBlock = "`r`n# === hades-qa preset BEGIN ===`r`n" + $presetYaml + "# === hades-qa preset END ===`r`n"

$final = $orig.TrimEnd() + "`r`n" + $mcpBlock + $presetBlock
Set-Content -Path $patchPath -Value $final -Encoding UTF8
Write-Output "patch_updated"
Write-Output ("new_size=" + (Get-Item $patchPath).Length)

Write-Output ""
Write-Output "=== 尾部确认 ==="
Get-Content $patchPath -Tail 22 | ForEach-Object { Write-Output ("  " + $_) }
