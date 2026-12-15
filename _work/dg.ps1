$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\dump3.txt"
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"
& cmd /c "`"$cli`" --profile web --dump-config > `"$out`" 2>&1"

$c = Get-Content $out -Raw -Encoding UTF8
$lines = @()
$i = $c.IndexOf("deepseek:")
if ($i -ge 0) {
    $lines += "=== dump 里的 deepseek provider ==="
    $lines += $c.Substring($i, [Math]::Min(500, $c.Length - $i))
} else {
    $lines += "[!] dump 里找不到 deepseek provider"
}
$i2 = $c.IndexOf("packyapi:")
if ($i2 -ge 0) { $lines += ""; $lines += "[i] packyapi 仍存在（保留但不使用）" }

[System.IO.File]::WriteAllLines("C:\Users\HPCT\dump3r.txt", $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
