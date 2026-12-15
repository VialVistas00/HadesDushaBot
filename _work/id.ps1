$ErrorActionPreference = "Continue"
Write-Output ("whoami=" + (whoami))
Write-Output ("USERNAME=" + $env:USERNAME)
Write-Output ("USERDOMAIN=" + $env:USERDOMAIN)
$me = [Security.Principal.WindowsIdentity]::GetCurrent()
Write-Output ("identity=" + $me.Name)
Write-Output ("sid=" + $me.User.Value)
