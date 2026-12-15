$ErrorActionPreference = "Continue"
$p = "C:\Users\HPCT\srf.py"
$c = Get-Content $p -Raw -Encoding UTF8
$c = $c.Replace('        for line in (r.get("flat") or []):', '        _flat = r.get("flat"));`r`n        if not isinstance(_flat, list): continue`r`n        for line in _flat:')
[System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
Write-Output "patched"
