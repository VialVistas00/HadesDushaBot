$ErrorActionPreference = "Continue"
Write-Output "=== .dsh 下的凭据/配置文件 ==="
Get-ChildItem "C:\Users\HPCT\.dsh" -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Output ("  " + $_.Name + "  " + $_.Length + "B")
}
Write-Output ""
Write-Output "=== storage 目录 ==="
Get-ChildItem "C:\Users\HPCT\.dsh\storages" -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.FullName.Replace("C:\Users\HPCT\.dsh\","")) }

Write-Output ""
Write-Output "=== 搜索 token / cookie 相关 ==="
Get-ChildItem "C:\Users\HPCT\.dsh" -Recurse -Include "*.json","*.yaml","*.txt" -ErrorAction SilentlyContinue |
    Where-Object { $_.Length -lt 10000 } |
    Select-Object -First 20 | ForEach-Object {
        $c = Get-Content $_.FullName -Raw -ErrorAction SilentlyContinue
        if ($c -match "token|Token|auth|cookie") {
            Write-Output ("  [匹配] " + $_.FullName.Replace("C:\Users\HPCT\.dsh\",""))
        }
    }
