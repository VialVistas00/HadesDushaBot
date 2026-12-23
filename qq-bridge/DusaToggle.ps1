param([switch]$Test)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$mutex=New-Object Threading.Mutex($false,'Global\DusaBridgeToggle')
try { $locked=$mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $locked=$true }
if(!$locked){return}
function Listening($port){
    return [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)
}
function Wait-Port($port,$wanted,$seconds){
    $until=(Get-Date).AddSeconds($seconds)
    while((Listening $port) -ne $wanted){
        if((Get-Date) -gt $until){throw "端口 $port 状态未按预期变化，请检查计划任务。"}
        Start-Sleep 1
    }
}
function Toggle-Dusa {
    $task=Get-ScheduledTask -TaskName QqBridge -TaskPath '\'
    if($task.Actions.Execute -ne 'C:\qq-bridge\start-bridge.bat'){throw '桥接任务路径有变化，已取消操作。'}
    if($task.State -eq 'Running'){
        Write-Host '正在停止杜莎…'
        Disable-ScheduledTask -InputObject $task | Out-Null
        Stop-ScheduledTask -TaskName QqBridge
        Wait-Port 3100 $false 20
        Write-Host '杜莎已停止收发。QQ 保持登录，再次双击即可启动。' -ForegroundColor Yellow
        return
    }
    if(Listening 3100){throw '3100 端口已被占用，未重复启动。'}
    foreach($dep in @('HadesKB:8137','HadesSvc:8090','NeroNet:3000','DshWeb:3080')){
        $name,$port=$dep.Split(':')
        if(!(Listening $port)){
            Write-Host "正在等待 $name …"
            if((Get-ScheduledTask -TaskName $name).State -ne 'Running'){Start-ScheduledTask -TaskName $name}
            Wait-Port $port $true 120
        }
    }
    Wait-Port 3001 $true 30
    Write-Host '正在启动杜莎…'
    Enable-ScheduledTask -TaskName QqBridge | Out-Null
    Start-ScheduledTask -TaskName QqBridge
    Wait-Port 3100 $true 40
    $cfg=Get-Content C:\qq-bridge\config.json -Raw -Encoding UTF8|ConvertFrom-Json
    $token=$cfg.onebot.httpAccessToken
    if(!$token){$token=$cfg.onebot.accessToken}
    $status=Invoke-RestMethod http://127.0.0.1:3000/get_status -Headers @{Authorization="Bearer $token"} -TimeoutSec 6
    if(!$status.data.online){throw '桥接已启动，QQ 未在线，请检查登录。'}
    Write-Host '杜莎已启动，QQ 在线。' -ForegroundColor Green
}
try {
    if($env:COMPUTERNAME -ne 'DESKTOP-H224ML6'){throw '目标电脑不匹配。'}
    if($Test){if(!(Listening 3100)){throw '请在机器人运行时测试。'};Toggle-Dusa;Toggle-Dusa}
    else {Toggle-Dusa}
    if(!$Test){Start-Sleep 4}
} catch {
    if($Test){throw}
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host '按回车关闭'
} finally {$mutex.ReleaseMutex();$mutex.Dispose()}

