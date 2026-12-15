$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\headless-test.txt"

$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

# headless 模式：单次问答，打印结果后退出。用它验证模型是否会调用 MCP 工具。
$prompt = "关羽形态怎么解锁？请务必先调用 hades_recipe 工具查询，再基于结果回答，并说明你调用了哪个工具。"

& cmd /c "`"$cli`" headless `"$prompt`" > `"$out`" 2>&1"

if (Test-Path $out) {
    $c = Get-Content $out -Raw -Encoding UTF8
    Write-Output ("out_len=" + $c.Length)
} else {
    Write-Output "no output"
}
