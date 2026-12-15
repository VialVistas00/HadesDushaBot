$ErrorActionPreference = "Continue"
$exe = "C:\Users\HPCT\QQ_installer.exe"
Write-Output ("installer_exists=" + (Test-Path $exe))
if (-not (Test-Path $exe)) { exit 1 }

Write-Output "starting silent install..."
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath $exe -ArgumentList "/S" -PassThru -Wait -ErrorAction SilentlyContinue
$sw.Stop()
if ($p) { Write-Output ("exit=" + $p.ExitCode + " seconds=" + [math]::Round($sw.Elapsed.TotalSeconds,1)) }
Write-Output "install_attempted"

Start-Sleep -Seconds 5
Write-Output "--- searching QQ install ---"
$paths = @(
  "C:\Program Files\Tencent\QQNT\QQ.exe",
  "C:\Program Files (x86)\Tencent\QQNT\QQ.exe",
  "C:\Users\HPCT\AppData\Local\Programs\Tencent\QQNT\QQ.exe",
  "C:\Program Files\Tencent\QQ\QQ.exe"
)
foreach ($pth in $paths) {
  if (Test-Path $pth) { Write-Output ("FOUND=" + $pth) }
}
$found = Get-ChildItem "C:\Program Files","C:\Program Files (x86)","C:\Users\HPCT\AppData\Local\Programs" -Filter "QQ.exe" -Recurse -Depth 4 -ErrorAction SilentlyContinue | Select-Object -First 3
if ($found) { foreach ($f in $found) { Write-Output ("SCAN_FOUND=" + $f.FullName) } } else { Write-Output "SCAN_NONE" }
