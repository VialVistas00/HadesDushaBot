$ErrorActionPreference = "Continue"
& tar -xzf "C:\Users\HPCT\preset-pack.tar.gz" -C "C:\qq-bridge"
Write-Output "extracted"
foreach ($p in @("dsh\agent-presets\hades-qa\agent.cordis.yml","dsh\agent-presets\hades-qa\preset.yml","plugins\qq-agent-presets\presets\hades-qa.patch.yml","plugins\qq-agent-presets\qq-tool-restrict.mjs")) {
    $f = Join-Path "C:\qq-bridge" $p
    if (Test-Path $f) { Write-Output ("  [OK] " + $p + "  " + (Get-Item $f).Length + "B") } else { Write-Output ("  [--] " + $p) }
}
