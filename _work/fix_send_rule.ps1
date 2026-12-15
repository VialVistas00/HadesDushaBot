$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$bak = $p + ".bak-send2-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8

# 强化发送规则：明确指出「查完必须立刻发，不能去 wait」
$old = '      **只发一次**，不要发两遍。发完就结束这一轮。'
$new = @'
      **只发一次**，不要发两遍。
      
      ⚠️ **最常见的错误：查完资料就直接去 qq_wait_for_messages 或 qq_set_wake_config，
      把答案丢在脑子里没发出去。** 这等于没回答，群友一个字都收不到。
      正确顺序永远是：查完 → **先发** → 才收尾。
      
      **收尾工具（qq_wait_for_messages / qq_mark_read / qq_set_wake_config）
      只有在「已经调用过发送工具」或者「决定这一轮不说话」时才能用。**
      你这一轮既然已经查了资料、想了答案，就必须发出去。
      
      自检：这一轮我调用过 qq_send_message / qq_send_group_message / qq_reply 吗？
      - 没有，而且我本来打算回答 → **立刻补上发送调用**，再去收尾。
      - 没有，而且我决定不回答 → 才能直接收尾。
'@

if ($c.Contains($old)) {
    $c = $c.Replace($old, $new)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "send_rule_strengthened"
} else {
    Write-Output "PATTERN_NOT_FOUND"
}

# 再补一条：唤醒条件不许自作主张打开 nameMention/question
$old2 = '      【绝对禁止】'
$new2 = @'
      【唤醒条件不许乱改】
      收尾时如果调用 qq_set_wake_config，triggers 必须是：
      atMention: true, nameMention: false, question: false
      **不许把 nameMention 或 question 改成 true** —— 那会让它在没人 @ 的时候
      乱插话，是明确被禁止的行为。

      【绝对禁止】
'@

if ($c.Contains($old2)) {
    $c = $c.Replace($old2, $new2)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "wake_rule_added"
} else {
    Write-Output "ANCHOR2_NOT_FOUND"
}

Write-Output ("new_len=" + (Get-Item $p).Length)
