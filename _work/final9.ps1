$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\final9.txt"
$lines = @()

$js = @"
const fs=require('fs');
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml')||require('js-yaml');
  const d=yaml.load(fs.readFileSync('C:/qq-bridge/dsh/agent-presets/hades-qa/agent.cordis.yml','utf8'));
  console.log('YAML_OK entries='+(Array.isArray(d)?d.length:'obj'));
}catch(e){console.log('YAML_ERR '+e.message.slice(0,200));}
"@
$js | Set-Content "C:\Users\HPCT\y9.js" -Encoding UTF8
$lines += ("  " + ((& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\y9.js" 2>&1) -join " "))

$lines += ""
$lines += "=== 人格里的关键规则 ==="
Select-String -Path "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml" -Pattern "答不上来时怎么处理|用 NPC 的原话|第一件事：按问题类型|查得不完整时怎么答" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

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
Start-Sleep -Seconds 40

$lines += ""
$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== 库规模 ==="
$py = "C:\Users\HPCT\tools\python\python.exe"
$lines += ("  " + (& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'));print('hades1=',len(d.get('hades1',{})),'hades2=',len(d.get('hades2',{})))" 2>&1))

$lines += ""
$lines += "=== 唤醒状态复核 ==="
$st = Get-Content "C:\qq-bridge\state\social-v2.json" -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($k in @("group:433850751","group:958971920")) {
    $wc = $st.conversations.$k.wakeConfig
    $lines += ("  " + $k + " mode=" + $wc.mode + " atMention=" + $wc.triggers.atMention + " nameMention=" + $wc.triggers.nameMention + " anyMessage=" + $wc.triggers.anyMessage)
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
