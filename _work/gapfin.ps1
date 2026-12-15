$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\gapfin.txt"
$lines = @()

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$lines += "=== 新规则确认 ==="
Select-String -Path $p -Pattern "查得不完整时怎么答|第 1 类|第 6 类|禁止的答法" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }
$lines += ("  persona_bytes=" + (Get-Item $p).Length)

# 用 python 校验 yaml（如果有 yaml 模块）
$py = "C:\Users\HPCT\tools\python\python.exe"
$chk = & $py -c "import yaml,sys;yaml.safe_load(open(r'$p',encoding='utf-8'));print('YAML_OK')" 2>&1
$lines += ("  yaml_check: " + $chk)

# 重启
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 4

Remove-Item "C:\qq-bridge\logs\dshweb.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 45
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $m = [regex]::Match($tl.Line, "token=(\S+)")
    if ($m.Success) {
        $c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c = $c -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $c, [System.Text.UTF8Encoding]::new($false))
    }
}
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 35

$lines += ""
$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
