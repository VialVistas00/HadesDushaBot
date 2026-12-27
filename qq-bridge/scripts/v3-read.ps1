# Read the installed report via an existing, trusted SSH connection.
# No stored passwords, no message sends and no state changes on the host.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^[A-Za-z0-9_][A-Za-z0-9_.-]*(@[A-Za-z0-9_][A-Za-z0-9_.-]*)?$')]
    [string]$HostAlias,
    [string]$IdentityFile,
    [switch]$Status,
    [switch]$Save
)
$ErrorActionPreference='Stop'
$remote='cd /d C:\qq-bridge && node scripts\v3-report.mjs --state state'
if($Status){$remote='cd /d C:\qq-bridge && node scripts\v3-control.mjs status state'}
$sshArgs=@('-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8')
if($IdentityFile){$sshArgs+=@('-i',(Resolve-Path -LiteralPath $IdentityFile).Path)}
$sshArgs+=@($HostAlias,$remote)
$old=[Console]::OutputEncoding
try {
    [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
    $lines=& ssh.exe @sshArgs
    if($LASTEXITCODE -ne 0){throw 'SSH report read failed.'}
    $report=($lines -join [Environment]::NewLine)
    if($Status){
        if(($report|ConvertFrom-Json).enabled -isnot [bool]){throw 'Invalid status response.'}
    } elseif(!$report.StartsWith('# ')){throw 'Invalid report response.'}
    if($Save){
        $dir=Join-Path (Split-Path -Parent $PSScriptRoot) 'state\review-reports'
        New-Item -ItemType Directory -Path $dir -Force|Out-Null
        $suffix=if($Status){'status.json'}else{'report.md'}
        $file=Join-Path $dir ((Get-Date -Format 'yyyyMMdd-HHmmssfff')+'-'+$suffix)
        $stream=[IO.File]::Open($file,[IO.FileMode]::CreateNew)
        try {
            $data=[Text.Encoding]::UTF8.GetBytes($report)
            $stream.Write($data,0,$data.Length)
        }finally{$stream.Dispose()}
        Write-Output $file
    }else{Write-Output $report}
}finally{[Console]::OutputEncoding=$old}
