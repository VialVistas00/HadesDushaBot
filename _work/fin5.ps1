$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fin5.txt"
$lines = @()

# YAML 校验
$js = @"
const fs=require('fs');
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml')||require('js-yaml');
  const d=yaml.load(fs.readFileSync('C:/qq-bridge/dsh/agent-presets/hades-qa/agent.cordis.yml','utf8'));
  console.log('YAML_OK entries='+(Array.isArray(d)?d.length:'obj'));
}catch(e){console.log('YAML_ERR '+e.message.slice(0,150));}
"@
$js | Set-Content "C:\Users\HPCT\y2.js" -Encoding UTF8
$lines += ("  " + ((& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\y2.js" 2>&1) -join " "))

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
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}
$lines += ""
$lines += "=== MCP 进程 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $lines += ("  " + $(if($_.CommandLine -like "*onebot*"){"onebot"}else{"hades-kb"})) }
$lines += ""
$lines += "=== 对话数据 ==="
$lines += ("  dialogs.json = " + [math]::Round((Get-Item "D:\hades-kb\index\dialogs.json").Length/1KB,1) + "KB")

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
