$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$bak = $p + ".bak-hades-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8
Write-Output ("len_before=" + $c.Length)

Write-Output ""
Write-Output "=== prefix 段落（前 60 行）==="
$lines = Get-Content $p -Encoding UTF8
for ($i = 0; $i -lt [Math]::Min(60, $lines.Count); $i++) { Write-Output ("  " + ($i+1) + ": " + $lines[$i]) }
