$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rs3.txt"
$lines = @()
foreach ($t in @("QqBridge","DshWeb")) { Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -or $_.CommandLine -like "*cli.js*web*" -or $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 4
Remove-Item "C:\qq-bridge\logs\dshweb.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 42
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
Start-Sleep -Seconds 38
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$py = "C:\Users\HPCT\tools\python\python.exe"
$lines += ("  库: " + (& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'));print('hades1=',len(d.get('hades1',{})),'hades2=',len(d.get('hades2',{})))" 2>&1))
$lines += ""
$lines += "=== 盾形态抽查 ==="
$chk = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
for q in ['盾2','盾3']:
    r = rl.lookup(q)
    print('  ' + q + ' -> ' + (rl.format_recipe(r) or '').split(chr(10))[0][:55])
"@
$chk | Set-Content "C:\Users\HPCT\final_chk.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\final_chk.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
