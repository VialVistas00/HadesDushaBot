$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fin7.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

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

$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$lines += "=== 数据 ==="
$lines += ("  dialogs.json = " + [math]::Round((Get-Item "D:\hades-kb\index\dialogs.json").Length/1KB,1) + "KB")
$lines += ("  " + (& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\dialogs.json',encoding='utf-8'));print('对话Event=',len(d),'台词=',sum(len(v) for v in d.values()))" 2>&1))
$lines += ("  " + (& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'));print('hades1=',len(d.get('hades1',{})),'hades2=',len(d.get('hades2',{})))" 2>&1))
$lines += ""
$lines += "=== 残留检查 ==="
$lines += ("  " + (& $py -c "
import json,re
d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'))
n=0
for g in d:
    for r in d[g].values():
        s=json.dumps(r,ensure_ascii=False)
        for w in ['月石之弓','冥河之剑','埃癸斯之盾','马尔丰之拳','伊格尼斯炮']:
            if w in s: n+=1
print('旧武器名残留',n,'处')" 2>&1))

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
