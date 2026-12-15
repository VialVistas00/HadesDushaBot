$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fixind.txt"
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Encoding UTF8
$lines = @()

# 第 217 行（索引 216）补缩进
if ($c[216] -match '^7\. mcp__hades-kb__hades_stats') {
    $c[216] = "      " + $c[216]
    $lines += "indent_fixed"
}

[System.IO.File]::WriteAllLines($p, $c, [System.Text.UTF8Encoding]::new($false))
$lines += ("  L217 now: [" + (Get-Content $p -Encoding UTF8)[216] + "]")

# YAML 校验
$js = @"
const fs=require('fs');
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml')||require('js-yaml');
  const d=yaml.load(fs.readFileSync('$($p -replace '\\','/')','utf8'));
  console.log('YAML_OK entries='+(Array.isArray(d)?d.length:'obj'));
}catch(e){console.log('YAML_ERR '+e.message.slice(0,180));}
"@
$js | Set-Content "C:\Users\HPCT\y4.js" -Encoding UTF8
$lines += ("  " + ((& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\y4.js" 2>&1) -join " "))

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
