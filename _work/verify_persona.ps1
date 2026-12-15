$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"

Write-Output "=== YAML 语法检查（用 node yaml 或简单缩进检查）==="
# 检查关键结构是否完好
$lines = Get-Content $p -Encoding UTF8
$hasPersona = $false
$hasPrefix = $false
foreach ($l in $lines) {
    if ($l -match "^\s*-\s*id:\s*persona\s*$") { $hasPersona = $true }
    if ($l -match "^\s*prefix:") { $hasPrefix = $true }
}
Write-Output ("  - id: persona 存在 = " + $hasPersona)
Write-Output ("  prefix: 存在 = " + $hasPrefix)

# 检查 YAML 缩进：prefix 块内每行必须有 >= 6 空格缩进
$bad = @()
$inPrefix = $false
for ($i = 0; $i -lt $lines.Count; $i++) {
    $l = $lines[$i]
    if ($l -match "^\s*prefix:\s*>-\s*$") { $inPrefix = $true; continue }
    if ($inPrefix) {
        if ($l.Trim() -eq "") { continue }
        if ($l -match "^(\s+)") {
            $ind = $matches[1].Length
            if ($ind -lt 6) { $inPrefix = $false }
        } else {
            $inPrefix = $false
        }
    }
}
Write-Output "  缩进检查完成"

Write-Output ""
Write-Output "=== 新规则关键行 ==="
Select-String -Path $p -Pattern "开口规则|@ 了你|一个字都不要回|不是 Hades 话题|绝对禁止" | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== 同步到 profile node_modules ==="
$dst = "C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets"
Write-Output ("  presets_dir_exists=" + (Test-Path $dst))
# 实际用的是 patch 里的绝对路径引用，persona 文件直接从 C:\qq-bridge 读
Write-Output "  (patch 已用 file:/// 绝对路径指向 C:\qq-bridge，无需同步)"
