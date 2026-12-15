# Remote exec helper (local machine -> VM DESKTOP-H224ML6 via passwordless SSH)
# Usage:
#   .\vm-run.ps1 -Cmd "hostname"
#   .\vm-run.ps1 -Script "D:\path\to\local.ps1"
#   .\vm-run.ps1 -PutOnly -LocalPath "a" -RemotePath "b"

param(
    [string]$Cmd,
    [string]$Script,
    [switch]$PutOnly,
    [string]$LocalPath,
    [string]$RemotePath
)

$ErrorActionPreference = 'Stop'

$VM_IP   = '192.168.122.129'
$VM_USER = 'HPCT'
$KEY     = Join-Path $env:USERPROFILE '.ssh\hades_kb_ed25519'
$TOOLS   = Join-Path (Split-Path -Parent $PSScriptRoot) '_tools'
$PUTTER  = Join-Path $TOOLS 'win_put.js'

function Do-Put {
    param([string]$Src, [string]$Dst)
    $result = & node $PUTTER $VM_IP $VM_USER '123456' $Src $Dst 2>&1
    $result | ForEach-Object { Write-Host "  $_" }
    if ($LASTEXITCODE -ne 0) {
        throw "upload failed: $Src"
    }
}

function Do-Run {
    param([string]$Line)
    & ssh -i $KEY -o StrictHostKeyChecking=no -o BatchMode=yes "$VM_USER@$VM_IP" $Line
}

if ($PutOnly) {
    Do-Put -Src $LocalPath -Dst $RemotePath
    exit 0
}

if ($Script) {
    if (-not (Test-Path $Script)) { throw "local script not found: $Script" }
    $leaf = Split-Path $Script -Leaf
    $dst = "C:\Users\$VM_USER\deploy\$leaf"
    Do-Put -Src $Script -Dst $dst
    Do-Run -Line "powershell -NoProfile -ExecutionPolicy Bypass -File $dst"
    exit $LASTEXITCODE
}

if ($Cmd) {
    Do-Run -Line $Cmd
    exit $LASTEXITCODE
}

Write-Host 'Usage:'
Write-Host '  vm-run.ps1 -Cmd "hostname"'
Write-Host '  vm-run.ps1 -Script "<local.ps1>"'
Write-Host '  vm-run.ps1 -PutOnly -LocalPath "<src>" -RemotePath "<dst>"'
