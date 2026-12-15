# Run PowerShell code on the VM using -EncodedCommand (no quoting issues).
#
# Usage:
#   .\vm-exec.ps1 -Code 'hostname'
#   .\vm-exec.ps1 -LocalScript "D:\path\x.ps1"

param(
    [string]$Code,
    [string]$LocalScript
)

$VM_IP   = '192.168.122.129'
$VM_USER = 'HPCT'
$KEY     = Join-Path $env:USERPROFILE '.ssh\hades_kb_ed25519'

if ($LocalScript) {
    if (-not (Test-Path $LocalScript)) { Write-Error "not found: $LocalScript"; exit 1 }
    $Code = Get-Content -LiteralPath $LocalScript -Raw -Encoding UTF8
}

if (-not $Code) {
    Write-Host 'Usage:'
    Write-Host '  vm-exec.ps1 -Code "<powershell code>"'
    Write-Host '  vm-exec.ps1 -LocalScript "<path.ps1>"'
    exit 2
}

# UTF-8 console so Chinese output survives the pipe
$wrapped = '$OutputEncoding=[Text.UTF8Encoding]::new();[Console]::OutputEncoding=[Text.UTF8Encoding]::new();' + $Code

$bytes = [System.Text.Encoding]::Unicode.GetBytes($wrapped)
$enc = [Convert]::ToBase64String($bytes)

$out = & ssh -i $KEY -o StrictHostKeyChecking=no -o BatchMode=yes "$VM_USER@$VM_IP" "powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $enc" 2>&1
$rc = $LASTEXITCODE
$out | ForEach-Object { Write-Output $_ }
exit $rc
