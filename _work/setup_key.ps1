$sshDir = 'C:\ProgramData\ssh'
if (-not (Test-Path $sshDir)) { New-Item -ItemType Directory -Force -Path $sshDir | Out-Null }
$ak = Join-Path $sshDir 'administrators_authorized_keys'
$line = 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIH7hAaN5LVl+CA7LEnVq5FOcAqUeyPGGZQGg9O2DB2JI hades-kb-upload'
if (Test-Path $ak) {
  $c = Get-Content $ak -Raw
  if ($c -notmatch [regex]::Escape($line)) { Add-Content -Path $ak -Value $line }
} else {
  Set-Content -Path $ak -Value $line -Encoding ASCII
}
icacls $ak /inheritance:r /grant 'Administrators:F' /grant 'SYSTEM:F' | Out-Null
Write-Output 'AUTHKEYS_OK'
Get-Content $ak | Select-Object -Last 1