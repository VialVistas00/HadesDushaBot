$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\mcp-env-verify.txt"
$lines = @()

$lines += "=== DSH 拉起的 MCP 进程命令行 ==="
$procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*hades_kb_mcp*" }
foreach ($p in $procs) {
    $lines += ("  pid=" + $p.ProcessId + " parent=" + $p.ParentProcessId)
}

$lines += ""
$lines += "=== 该进程的实际环境变量（查 HADES_KB_TOKEN）==="
if ($procs) {
    $targetPid = $procs[0].ProcessId
    $lines += ("  目标 pid=" + $targetPid)
    # 用 WMI 读不到子进程 env，改用 tasklist /v 或直接看 profile 配置
    $lines += "  （Windows 无法直接读其他进程 env，改看 profile 配置是否正确加载）"
}

$lines += ""
$lines += "=== profile patch 里 env 段 ==="
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$idx = (Select-String -Path $patch -Pattern "mcp-hades-kb").LineNumber
$all = Get-Content $patch -Encoding UTF8
for ($i = $idx - 1; $i -lt [Math]::Min($idx + 14, $all.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $all[$i])
}

$lines += ""
$lines += "=== dump-config 确认 env 被合成进去 ==="
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"
& cmd /c "`"$cli`" --profile web --dump-config > C:\Users\HPCT\dump2.txt 2>&1"
if (Test-Path "C:\Users\HPCT\dump2.txt") {
    $c = Get-Content "C:\Users\HPCT\dump2.txt" -Raw -Encoding UTF8
    $i2 = $c.IndexOf("mcp-hades-kb")
    if ($i2 -ge 0) {
        $seg = $c.Substring($i2, [Math]::Min(600, $c.Length - $i2))
        $lines += ($seg -split "`n")
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
