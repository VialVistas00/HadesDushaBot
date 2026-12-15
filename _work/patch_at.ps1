$ErrorActionPreference = "Continue"
$bridge = "C:\qq-bridge\src\bridge.js"

# 备份
$bak = $bridge + ".bak-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $bridge $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $bridge -Raw -Encoding UTF8

$old = @'
    const resolveAtName = async (qq) => {
      // 只有群聊才需要把 @QQ号 解析成群名片/昵称；私聊没有群成员概念
      if (kind !== 'group') return null;
      return resolveGroupMemberName(event.group_id, qq);
    };
'@

$new = @'
    const resolveAtName = async (qq) => {
      // 只有群聊才需要把 @QQ号 解析成群名片/昵称；私聊没有群成员概念
      if (kind !== 'group') return null;
      // @ 的对象是机器人自己时，要翻译成「你」。
      // 否则模型看到的是 "@杜莎 关羽怎么解锁"，会把「杜莎」当成另一个聊天对象，
      // 于是回答"被 @ 的不是我"。这是身份映射问题，不是模型理解问题。
      if (String(qq) === String(event.self_id ?? '')) return '\u4f60';
      return resolveGroupMemberName(event.group_id, qq);
    };
'@

if ($c.Contains($old)) {
    $c = $c.Replace($old, $new)
    Set-Content -Path $bridge -Value $c -Encoding UTF8
    Write-Output "patched_ok"
} else {
    Write-Output "pattern_not_found"
}

# 验证
Select-String -Path $bridge -Pattern "翻译成「你」|return '你'" -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim())
}

# node 语法检查
Write-Output ""
Write-Output "=== 语法检查 ==="
& node --check $bridge 2>&1 | Select-Object -First 5 | ForEach-Object { Write-Output ("  " + $_) }
if ($LASTEXITCODE -eq 0) { Write-Output "  SYNTAX_OK" }
