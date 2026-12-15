$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fv.txt"
$lines = @()

$js = @"
const fs=require('fs');
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml');
  const d=yaml.load(fs.readFileSync('C:/qq-bridge/dsh/agent-presets/hades-qa/agent.cordis.yml','utf8'));
  console.log('YAML_OK entries='+(Array.isArray(d)?d.length:'obj'));
}catch(e){console.log('YAML_ERR '+e.message.slice(0,200));}
"@
$js | Set-Content "C:\Users\HPCT\yf.js" -Encoding UTF8
$lines += ((& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\yf.js" 2>&1) -join " ")

$lines += ""
$lines += "=== 服务 ==="
foreach ($t in @("HadesKB","NeroNet","DshWeb","QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $lines += ("  " + $t + " = " + $(if($x){$x.State}else{"missing"}))
}

$lines += ""
$lines += "=== 人格关键规则 ==="
Select-String -Path "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml" -Pattern "答不上来时怎么处理|用 NPC 的原话|第一件事：按问题类型" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

$lines += ""
$lines += "=== 唤醒状态 ==="
$st = Get-Content "C:\qq-bridge\state\social-v2.json" -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($k in @("group:433850751","group:958971920")) {
    $wc = $st.conversations.$k.wakeConfig
    $lines += ("  " + $k)
    $lines += ("    mode=" + $wc.mode + "  atMention=" + $wc.triggers.atMention + "  nameMention=" + $wc.triggers.nameMention + "  question=" + $wc.triggers.question + "  anyMessage=" + $wc.triggers.anyMessage)
}

$lines += ""
$lines += "=== 库规模 ==="
$py = "C:\Users\HPCT\tools\python\python.exe"
$lines += ("  " + (& $py -c "import json;d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'));print('hades1=',len(d.get('hades1',{})),'hades2=',len(d.get('hades2',{})))" 2>&1))

$lines += ""
$lines += "=== 桥接进程 ==="
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*mcp-onebot*" -or $_.CommandLine -like "*hades_kb_mcp*" } |
    ForEach-Object { $lines += ("  " + $(if($_.CommandLine -like "*onebot*"){"onebot"}else{"hades-kb"})) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
