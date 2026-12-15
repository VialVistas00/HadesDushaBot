// Fix bridge.js at-mention-only enforcement.
// Bug: L5416-5420 overrides pickWakeTriggersV2 with current.triggers,
//      and L5435-5439 sets anyMessage=true in active mode.
// Result: at-mention lock breaks; bot chats with random group messages.
const fs = require('fs');
const p = 'C:\\qq-bridge\\src\\bridge.js';

let src = fs.readFileSync(p, 'utf8');

if (src.includes('[ATONLY-FIX]')) {
  console.log('SKIP already patched');
  process.exit(0);
}

const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
const bak = p + '.bak-atonly-' + stamp;
fs.copyFileSync(p, bak);
console.log('BACKUP ' + require('path').basename(bak));

let n = 0;

// --- Fix 1: do not override triggers from current state ---
const old1 = [
  "              ...pickWakeTriggersV2(inputTriggers, current.triggers),",
  "              atMention: normalizeTriggerBool('atMention', current.triggers.atMention === true),",
  "              nameMention: normalizeTriggerBool('nameMention', current.triggers.nameMention === true),",
  "              question: normalizeTriggerBool('question', current.triggers.question === true),",
  "              anyMessage: normalizeTriggerBool('anyMessage', current.triggers.anyMessage === true),",
  "              poke: normalizeTriggerBool('poke', current.triggers.poke === true),"
].join('\n');

const new1 = "              // [ATONLY-FIX] obey pickWakeTriggersV2 unconditionally\n" +
  "              ...pickWakeTriggersV2(inputTriggers, current.triggers),";

if (src.includes(old1)) {
  src = src.replace(old1, new1);
  n++;
  console.log('OK fix1 triggers-override removed');
} else {
  console.log('MISS fix1');
}

// --- Fix 2: active mode must not force anyMessage ---
const old2 = [
  "          if (next.mode === 'active') {",
  "            next.infinite = true;",
  "            next.sleepUntil = null;",
  "            next.triggers.anyMessage = true;",
  "          }"
].join('\n');

const new2 = [
  "          if (next.mode === 'active') {",
  "            next.infinite = true;",
  "            next.sleepUntil = null;",
  "            // [ATONLY-FIX] removed anyMessage=true (bypassed at-mention lock)",
  "          }"
].join('\n');

if (src.includes(old2)) {
  src = src.replace(old2, new2);
  n++;
  console.log('OK fix2 active-anyMessage removed');
} else {
  console.log('MISS fix2');
}

// --- Fix 3: final gate after next object closes ---
const gate = [
  "",
  "          // [ATONLY-FIX] final gate: enforce at-mention only no matter what the model sends",
  "          {",
  "            const _w = cfg.socialV2?.wake ?? {};",
  "            if (_w.recommendedAtMention === true) {",
  "              next.triggers.atMention = true;",
  "              if (_w.recommendedNameMention === false) next.triggers.nameMention = false;",
  "              if (_w.recommendedQuestion === false) next.triggers.question = false;",
  "              if (_w.recommendedPoke === false) next.triggers.poke = false;",
  "              next.triggers.anyMessage = false;",
  "              if (Array.isArray(_w.recommendedKeywords) && _w.recommendedKeywords.length === 0) {",
  "                next.triggers.keywords = [];",
  "              }",
  "              if (Number(_w.recommendedProbability) === 0) next.triggers.probability = 0;",
  "            }",
  "          }",
  ""
].join('\n');

// find the closing of `const next = {...};` -- it is followed by the diving comment
const marker = "          };\n          // ";
const idx = src.indexOf(marker, src.indexOf('const next = {'));
if (idx > 0) {
  src = src.slice(0, idx + 13) + gate + src.slice(idx + 13);
  n++;
  console.log('OK fix3 final gate inserted');
} else {
  console.log('MISS fix3');
}

if (n > 0) {
  fs.writeFileSync(p, src, 'utf8');
  console.log('WROTE ' + n + ' changes');
} else {
  console.log('NO CHANGE');
}
