$ErrorActionPreference = 'SilentlyContinue'
$os = Get-CimInstance Win32_OperatingSystem
Write-Output "OS=$($os.Caption)"
Write-Output "PSVER=$($PSVersionTable.PSVersion)"
Write-Output "HOST=$(hostname)"
Write-Output "USER=$(whoami)"
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Write-Output "ADMIN=$isAdmin"
$memTotal = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
$memFree = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
Write-Output "MEM_TOTAL_GB=$memTotal"
Write-Output "MEM_FREE_GB=$memFree"
foreach ($d in (Get-PSDrive -PSProvider FileSystem)) {
    if ($d.Free -ne $null) {
        $freeGb = [math]::Round($d.Free / 1GB, 1)
        Write-Output "DRIVE_$($d.Name)=${freeGb}GB"
    }
}
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) { Write-Output "PYTHON=$($py.Source)" } else { Write-Output "PYTHON=none" }
$node = Get-Command node -ErrorAction SilentlyContinue
if ($node) { Write-Output "NODE=$($node.Source)" } else { Write-Output "NODE=none" }
$ssh = Get-Service sshd -ErrorAction SilentlyContinue
if ($ssh) { Write-Output "SSHD=$($ssh.Status)" } else { Write-Output "SSHD=none" }
Write-Output "DESKTOP=$([Environment]::GetFolderPath('Desktop'))"
$qq = @()
foreach ($base in @('C:\Program Files', 'C:\Program Files (x86)', 'C:\Users\HPCT\AppData\Local\Programs')) {
    if (Test-Path $base) {
        $found = Get-ChildItem $base -Directory -ErrorAction SilentlyContinue |
                 Where-Object { $_.Name -match 'QQ|Tencent|NeroNet' }
        foreach ($f in $found) { $qq += $f.FullName }
    }
}
if ($qq.Count -gt 0) { foreach ($q in $qq) { Write-Output "INSTALLED=$q" } } else { Write-Output "INSTALLED=none" }
Write-Output "DONE"
