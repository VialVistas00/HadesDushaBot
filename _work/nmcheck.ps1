$ErrorActionPreference = "Continue"

$nm = "C:\Users\HPCT\.dsh\profiles\node_modules"
Write-Output ("node_modules exists=" + (Test-Path $nm))
if (Test-Path $nm) {
    Write-Output "=== 顶层内容 ==="
    Get-ChildItem $nm -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_.Name + "  " + $(if($_.PSIsContainer){"<DIR>"}else{"LINK:"+$_.LinkTarget})) }

    Write-Output ""
    Write-Output "=== @deepseek-ai 下的包 ==="
    $d = Join-Path $nm "@deepseek-ai"
    if (Test-Path $d) {
        Get-ChildItem $d -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*mcp*" } | ForEach-Object { Write-Output ("  MCP: " + $_.Name) }
        $count = (Get-ChildItem $d -ErrorAction SilentlyContinue | Measure-Object).Count
        Write-Output ("  总包数=" + $count)
    }
}

Write-Output ""
Write-Output "=== .npmrc / package.json（profile 层）==="
$pkg = "C:\Users\HPCT\.dsh\profiles\web\package.json"
Get-Content $pkg -Raw -ErrorAction SilentlyContinue | ForEach-Object { Write-Output $_ }
