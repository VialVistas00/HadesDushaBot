$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fin11.txt"
$lines = @()

$js = @"
const fs=require('fs');
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml');
  const d=yaml.load(fs.readFileSync('C:/qq-bridge/dsh/agent-presets/hades-qa/agent.cordis.yml','utf8'));
  console.log('YAML_OK entries='+(Array.isArray(d)?d.length:'obj'));
}catch(e){console.log('YAML_ERR '+e.message.slice(0,200));}
"@
$js | Set-Content "C:\Users\HPCT\y11.js" -Encoding UTF8
$lines += ((& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\y11.js" 2>&1) -join " ")

# 重启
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

$lines += ""
$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$lines += "=== MCP 工具数 ==="
$tc = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import hades_kb_mcp as m
print('  工具:', sorted(m.TOOLS.keys()))
"@
$tc | Set-Content "C:\Users\HPCT\tl2.py" -Encoding UTF8
$lines += (& "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\tl2.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
