$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\final4.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += "=== 最终库规模 ==="
$lines += ((& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'));print('hades1=',len(d.get('hades1',{})),'hades2=',len(d.get('hades2',{})))" 2>&1))

$lines += ""
$lines += "=== 残留原始字段名检查 ==="
$chk = & $py -c "
import json,re
d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'))
R=re.compile(r'(Required[A-Za-z]*|NamedRequirements[A-Za-z]*)')
n=0
for g in d:
    for r in d[g].values():
        f=r.get('flat')
        if not isinstance(f,list): continue
        for l in f:
            if isinstance(l,str) and R.search(l) and '必须' not in l and '即可' not in l:
                n+=1
print('残留',n,'处')
" 2>&1
$lines += ("  " + $chk)

$lines += ""
$lines += "=== 重启服务 ==="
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

foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
