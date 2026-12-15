$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fn.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

# 修 bow4 的别名：把「月石之弓4」改成「索心弓4」
$p = "D:\hades-kb\data\community_faq.json"
$c = Get-Content $p -Raw -Encoding UTF8
$c = $c.Replace('"月石之弓4"', '"索心弓4"')
[System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
$lines += "alias_fixed"

$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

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
        $c2 = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $c2 = $c2 -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $m.Groups[1].Value + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $c2, [System.Text.UTF8Encoding]::new($false))
    }
}
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 35

$lines += ""
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$lines += ("  旧武器名残留: " + (& $py -c "
import json
d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'))
n=0
for g in d:
    for r in d[g].values():
        s=json.dumps(r,ensure_ascii=False)
        for w in ['月石之弓','冥河之剑','埃癸斯之盾','马尔丰之拳','伊格尼斯炮']:
            if w in s: n+=1
print(n,'处')" 2>&1))

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
