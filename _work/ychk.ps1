$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\yamlchk.txt"
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"

# 用 DSH 自己的 yaml 库校验
$js = @"
const fs=require('fs');
const path='$($p -replace '\\','/')';
try{
  const yaml=require('C:/qq-bridge/node_modules/js-yaml')||require('js-yaml');
  const d=yaml.load(fs.readFileSync(path,'utf8'));
  console.log('YAML_OK entries='+ (Array.isArray(d)?d.length:'obj'));
}catch(e){
  console.log('YAML_ERR '+e.message.slice(0,200));
}
"@
$js | Set-Content "C:\Users\HPCT\ychk.js" -Encoding UTF8
$r = & "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\ychk.js" 2>&1
Write-Output ("  " + ($r -join " "))
