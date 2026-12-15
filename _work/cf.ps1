$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Output ("  provider = " + $cfg.dsh.provider)
Write-Output ("  model    = " + $cfg.dsh.model)
