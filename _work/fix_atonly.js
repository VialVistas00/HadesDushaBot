// 修复 bridge.js 的 @-only 强制锁定漏洞。
//
// 问题（2026-11-26 实测代码）：
//   L5416-5420 用 normalizeTriggerBool(..., current.triggers.X) 把
//               pickWakeTriggersV2 的强制收敛结果又覆盖回会话旧值；
//   L5435-5439 的 active 分支把 anyMessage 强制设为 true。
//   结果：模型一旦切 active、或历史会话里开过 nameMention，
//        @ 锁定完全失效 → 对群友闲聊乱插话。
//
// 修法：
//   1) L5416-5420 改为无条件服从 pickWakeTriggersV2 的结果；
//   2) active 分支不再动 anyMessage；
//   3) 加一道最终闸门 enforceHadesAtMentionOnly()，在 next 构造完成后强制收口。
//
// 备份后原地替换，幂等（重复执行不会重复改）。

const fs = require('fs');
const path = 'C:\\qq-bridge\\src\\bridge.js';

let src = fs.readFileSync(path, 'utf8');

// ── 幂等检查 ────────────────────────────────────────────────────────────────
if (src.includes('// [ATONLY-FIX]')) {
  console.log('[SKIP] 已经打过补丁');
  process.exit(0);
}

const backup = path + '.bak-atonly-' + new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
fs.copyFileSync(path, backup);
console.log('[OK] 备份 -> ' + path.basename(backup));

let changed = 0;

// ── 修复 1：triggers 不再被 current 覆盖 ────────────────────────────────────
const oldTriggers = `              // 只带已知字段（见 WAKE_TRIGGER_KEYS 的说明）；未知键一律丢弃。
              ...pickWakeTriggersV2(inputTriggers, current.triggers),
              atMention: normalizeTriggerBool('atMention', current.triggers.atMention === true),
              nameMention: normalizeTriggerBool('nameMention', current.triggers.nameMention === true),
              question: normalizeTriggerBool('question', current.triggers.question === true),
              anyMessage: normalizeTriggerBool('anyMessage', current.triggers.anyMessage === true),
              poke: normalizeTriggerBool('poke', current.triggers.poke === true),
              keywords: nextKeywords`;

const newTriggers = `              // [ATONLY-FIX] 只带已知字段；且**无条件**服从 pickWakeTriggersV2 的收口结果。
              // 原实现用 current.triggers.X 覆盖，会让历史会话里的 nameMention/question
              // 反复复活，导致 @ 锁定失效（实测 2026-11-26）。
              ...pickWakeTriggersV2(inputTriggers, current.triggers),
              keywords: nextKeywords`;

if (src.includes(oldTriggers)) {
  src = src.replace(oldTriggers, newTriggers);
  changed++;
  console.log('[OK] 修复 1：triggers 不再被 current.triggers 覆盖');
} else {
  console.log('[!] 修复 1 未匹配');
}

// ── 修复 2：active 分支不再强制 anyMessage ──────────────────────────────────
const oldActive = `          if (next.mode === 'active') {
            next.infinite = true;
            next.sleepUntil = null;
            next.triggers.anyMessage = true;
          }`;

const newActive = `          if (next.mode === 'active') {
            next.infinite = true;
            next.sleepUntil = null;
            // [ATONLY-FIX] 这里原本强制 anyMessage = true，
            // 会让 active 模式退化成「每条消息都唤醒」，绕开 @ 锁定。取消。
          }`;

if (src.includes(oldActive)) {
  src = src.replace(oldActive, newActive);
  changed++;
  console.log('[OK] 修复 2：active 模式不再强制 anyMessage');
} else {
  console.log('[!] 修复 2 未匹配');
}

// ── 修复 3：构造完 next 后加最终闸门 ────────────────────────────────────────
const anchor = `            batchWindowMs: Number.isFinite(Number(input.batchWindowMs)) && Number(input.batchWindowMs) >= 1000`;
const gate = `            batchWindowMs: Number.isFinite(Number(input.batchWindowMs)) && Number(input.batchWindowMs) >= 1000`;

const gateInsert = `
          // [ATONLY-FIX] 最终闸门：无论模型怎么传参、会话历史是什么状态，
          // 只要配置里声明了「只响应 @」，这里做最后一次强制收口。
          {
            const _w = cfg.socialV2?.wake ?? {};
            if (_w.recommendedAtMention === true) {
              next.triggers.atMention = true;
              if (_w.recommendedNameMention === false) next.triggers.nameMention = false;
              if (_w.recommendedQuestion === false) next.triggers.question = false;
              if (_w.recommendedPoke === false) next.triggers.poke = false;
              next.triggers.anyMessage = false;
              if (Array.isArray(_w.recommendedKeywords) && _w.recommendedKeywords.length === 0) {
                next.triggers.keywords = [];
              }
              if (Number(_w.recommendedProbability) === 0) next.triggers.probability = 0;
            }
          }
`;

// 插在 next 对象闭合（L5430 的 }; ）之后、diving 判断之前
const closeAnchor = `          };
          // 从 active 切回 diving 时，若 AI 没显式保留 anyMessage，则清除，避免"潜水=每条都唤醒"的语义矛盾。`;

if (src.includes(closeAnchor)) {
  src = src.replace(closeAnchor, `          };\n${gateInsert}          // 从 active 切回 diving 时，若 AI 没显式保留 anyMessage，则清除，避免"潜水=每条都唤醒"的语义矛盾。`);
  changed++;
  console.log('[OK] 修复 3：加最终闸门');
} else {
  console.log('[!] 修复 3 未匹配，尝试宽松匹配');
  const loose = /(\n\s*\};\n\s*\/\/ 从 active 切回 diving)/;
  if (loose.test(src)) {
    src = src.replace(loose, `\n          };\n${gateInsert}// 从 active 切回 diving`);
    changed++;
    console.log('[OK] 修复 3（宽松匹配）');
  }
}

if (changed > 0) {
  fs.writeFileSync(path, src, 'utf8');
  console.log('[OK] 已写回，共修改 ' + changed + ' 处');
} else {
  console.log('[!] 没有任何修改');
}
