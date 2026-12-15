$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\src\bridge.js"
$lines = Get-Content $p -Encoding UTF8

# 在 pickWakeTriggersV2 里，对 atMention 之外的三项做强制覆盖
$old = @'
  function pickWakeTriggersV2(source, fallback = {}) {
    const out = {};
    const src = source && typeof source === 'object' ? source : {};
    const fb = fallback && typeof fallback === 'object' ? fallback : {};
    for (const name of WAKE_TRIGGER_KEYS) {
      const value = Object.prototype.hasOwnProperty.call(src, name) ? src[name] : fb[name];
      if (value !== undefined) out[name] = value;
    }
    return out;
  }
'@

$new = @'
  function pickWakeTriggersV2(source, fallback = {}) {
    const out = {};
    const src = source && typeof source === 'object' ? source : {};
    const fb = fallback && typeof fallback === 'object' ? fallback : {};
    for (const name of WAKE_TRIGGER_KEYS) {
      const value = Object.prototype.hasOwnProperty.call(src, name) ? src[name] : fb[name];
      if (value !== undefined) out[name] = value;
    }
    // 强制收口：Hades 资料机器人只应在被 @ 时开口。
    // 模型调用 qq_set_wake_config 时经常自作主张把 nameMention / question 打开
    // （实测 2026-11-25：一次唤醒后 triggers 变成 atMention:true, nameMention:true,
    // question:true，随后开始对群友闲聊插话）。配置层关掉不够，这里做最后一道闸。
    const w = cfg.socialV2?.wake ?? {};
    if (w.recommendedNameMention === false) out.nameMention = false;
    if (w.recommendedQuestion === false) out.question = false;
    if (w.recommendedPoke === false) out.poke = false;
    if (w.recommendedAtMention === true) out.atMention = true;
    if (Array.isArray(w.recommendedKeywords) && w.recommendedKeywords.length === 0) out.keywords = [];
    if (Number(w.recommendedProbability) === 0) out.probability = 0;
    out.anyMessage = false;
    return out;
  }
'@

if ($lines -contains "" ) { }
$c = $lines -join "`n"

if ($c.Contains($old)) {
    $c = $c.Replace($old, $new)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "WAKE_LOCK_APPLIED"
} else {
    Write-Output "PATTERN_NOT_FOUND"
    # 尝试宽松匹配
    $idx = $c.IndexOf("function pickWakeTriggersV2")
    Write-Output ("index = " + $idx)
}
