// Minimal, surgical fix for at-mention-only enforcement.
// Only touches two things:
//   1) pickWakeTriggersV2  -> add a hard gate at the end (already exists, extend it)
//   2) the caller          -> stop overriding its result with current.triggers
// We do NOT touch the active-mode branch object shape, avoiding brace damage.
const fs = require('fs');
const path = require('path');
const p = 'C:\\qq-bridge\\src\\bridge.js';
let src = fs.readFileSync(p, 'utf8');

if (src.includes('[ATONLY-FIX-v2]')) {
  console.log('SKIP already patched');
  process.exit(0);
}

const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
fs.copyFileSync(p, p + '.bak-v2-' + stamp);
console.log('BACKUP ok');

let n = 0;

// ---- Fix A: caller must not override pickWakeTriggersV2 output ----
// Remove exactly these 5 override lines, keep the spread.
const overrides = [
  "              atMention: normalizeTriggerBool('atMention', current.triggers.atMention === true),",
  "              nameMention: normalizeTriggerBool('nameMention', current.triggers.nameMention === true),",
  "              question: normalizeTriggerBool('question', current.triggers.question === true),",
  "              anyMessage: normalizeTriggerBool('anyMessage', current.triggers.anyMessage === true),",
  "              poke: normalizeTriggerBool('poke', current.triggers.poke === true),"
];

for (const line of overrides) {
  const withNl = line + '\n';
  if (src.includes(withNl)) {
    src = src.replace(withNl, '');
    n++;
  } else if (src.includes(line)) {
    src = src.replace(line, '');
    n++;
  }
}
console.log('Fix A removed override lines: ' + n);

// ---- Fix B: active mode must not set anyMessage=true ----
const activeLine = "            next.triggers.anyMessage = true;";
const activeIdx = src.indexOf(activeLine);
if (activeIdx > -1) {
  // only replace when it sits inside the active-mode branch: check preceding 120 chars
  const before = src.slice(Math.max(0, activeIdx - 160), activeIdx);
  if (before.includes("if (next.mode === 'active')")) {
    src = src.slice(0, activeIdx) +
      "            // [ATONLY-FIX-v2] removed: anyMessage=true would bypass at-mention lock" +
      src.slice(activeIdx + activeLine.length);
    console.log('Fix B removed active anyMessage=true');
    n++;
  } else {
    console.log('Fix B: line found but not in active branch, skipped');
  }
} else {
  console.log('Fix B: line not found');
}

// ---- Fix C: strengthen pickWakeTriggersV2 final gate ----
// It already sets anyMessage=false; make it also force mode-independent safety.
const gateAnchor = "    out.anyMessage = false;\n    return out;\n  }";
const gateNew = [
  "    // [ATONLY-FIX-v2] hard gate: when config says at-mention-only,",
  "    // force all other triggers off no matter what the model passed in.",
  "    if (w.recommendedAtMention === true) {",
  "      out.atMention = true;",
  "      if (w.recommendedNameMention === false) out.nameMention = false;",
  "      if (w.recommendedQuestion === false) out.question = false;",
  "      if (w.recommendedPoke === false) out.poke = false;",
  "      if (Array.isArray(w.recommendedKeywords) && w.recommendedKeywords.length === 0) out.keywords = [];",
  "      if (Number(w.recommendedProbability) === 0) out.probability = 0;",
  "    }",
  "    out.anyMessage = false;",
  "    return out;",
  "  }"
].join('\n');

if (src.includes(gateAnchor)) {
  src = src.replace(gateAnchor, gateNew);
  console.log('Fix C strengthened pickWakeTriggersV2');
  n++;
} else {
  console.log('Fix C: anchor not found');
}

fs.writeFileSync(p, src, 'utf8');
console.log('WROTE changes=' + n);
