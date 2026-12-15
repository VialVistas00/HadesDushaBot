$ErrorActionPreference = "Continue"
Write-Output "=== 端口监听（用 netstat）==="
& netstat -ano | Select-String ":5100|:3000|:3001|:5099" | Select-Object -First 8 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== get_login_info ==="
$li = & curl.exe -s --max-time 10 "http://127.0.0.1:3000/get_login_info" 2>&1
Write-Output ("  " + $li)

Write-Output ""
Write-Output "=== 读 onebot 配置（token 等）==="
$cfgPath = "C:\NeroNet\data\config\onebot_3040423776.json"
if (Test-Path $cfgPath) {
    $cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
    Write-Output ("  mode=" + $cfg.mode)
    foreach ($srv in $cfg.networks.httpServers) {
        Write-Output ("  httpServer: " + $srv.host + ":" + $srv.port + " token=" + $srv.accessToken)
    }
    foreach ($ws in $cfg.networks.wsServers) {
        Write-Output ("  wsServer: " + $ws.host + ":" + $ws.port + " token=" + $ws.accessToken + " role=" + $ws.role)
    }
} else { Write-Output "  配置文件不存在" }
