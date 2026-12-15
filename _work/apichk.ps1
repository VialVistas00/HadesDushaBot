$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\apichk.txt"
$lines = @()

$lines += "=== 1. 桥接实际使用的 provider / model ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  dsh.provider = " + $cfg.dsh.provider)
$lines += ("  dsh.model    = " + $cfg.dsh.model)
$lines += ("  dsh.baseUrl  = " + $cfg.dsh.baseUrl)
$lines += ("  dsh.authToken(前8位) = " + $(if($cfg.dsh.authToken){$cfg.dsh.authToken.Substring(0,8)}else{"(空)"}))

$lines += ""
$lines += "=== 2. DSH profile 里配置了哪些 provider ==="
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$all = Get-Content $patch -Encoding UTF8
$inProv = $false
for ($i = 0; $i -lt $all.Count; $i++) {
    $l = $all[$i]
    if ($l -match "^\s*providers:") { $inProv = $true; $lines += ("  L" + ($i+1) + ": " + $l.Trim()); continue }
    if ($inProv) {
        if ($l -match "^\s{6}([a-zA-Z0-9_-]+):\s*$") {
            $lines += ("  provider: " + $matches[1] + "  (L" + ($i+1) + ")")
        }
        if ($l -match "^\s*-\s*id:\s*ui-chat") { $inProv = $false }
    }
}

$lines += ""
$lines += "=== 3. 已保存的 API key（凭据存储）==="
$cred = "C:\Users\HPCT\.dsh\.credentials.yaml"
if (Test-Path $cred) {
    Get-Content $cred | Select-String -Pattern "API_KEY|apiKey|deepseek|packy|DEEPSEEK" | Select-Object -First 10 | ForEach-Object { $lines += ("  " + $_.Line.Trim()) }
} else { $lines += "  (无凭据文件)" }

$lines += ""
$lines += "=== 4. 最近的 token 用量记录（哪个 provider 在花） ==="
$usage = "C:\qq-bridge\state\token-usage.jsonl"
if (Test-Path $usage) {
    $last = Get-Content $usage -Tail 5 -ErrorAction SilentlyContinue
    foreach ($l in $last) { $lines += ("  " + $l.Substring(0, [Math]::Min(220, $l.Length))) }
} else { $lines += "  (无用量记录)" }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
