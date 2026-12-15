$ErrorActionPreference = "Continue"

Write-Output "=== 全盘找 dsh-mcp-client ==="
$roots = @(
    "C:\Users\HPCT\.dsh",
    "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources"
)
foreach ($r in $roots) {
    if (Test-Path $r) {
        # 目录名精确匹配
        $dirs = Get-ChildItem $r -Recurse -Directory -Filter "dsh-mcp-client" -ErrorAction SilentlyContinue | Select-Object -First 5
        foreach ($d in $dirs) { Write-Output ("  [DIR] " + $d.FullName) }
    }
}

Write-Output ""
Write-Output "=== .dsh 目录结构 ==="
Get-ChildItem "C:\Users\HPCT\.dsh" -Directory -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name) }

Write-Output ""
Write-Output "=== profiles 目录内容 ==="
Get-ChildItem "C:\Users\HPCT\.dsh\profiles" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name + "  " + $(if($_.PSIsContainer){"<DIR>"}else{$_.Length})) }

Write-Output ""
Write-Output "=== app.asar.unpacked\dsh 下有哪些包 ==="
$d = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai"
if (Test-Path $d) {
    Get-ChildItem $d -Directory -ErrorAction SilentlyContinue | Select-Object -First 30 | ForEach-Object { Write-Output ("  " + $_.Name) }
} else { Write-Output "  路径不存在" }
