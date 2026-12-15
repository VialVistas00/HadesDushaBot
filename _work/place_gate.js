// Precisely place the [ATONLY-FIX] gate.
// Anchor: the triggers block ends with `keywords: nextKeywords` then `},`
// then batchWindowMs..., then `};` closing `next`.
const fs = require('fs');
const p = 'C:\\qq-bridge\\src\\bridge.js';
let src = fs.readFileSync(p, 'utf8');

const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
fs.copyFileSync(p, p + '.bak-precise-' + stamp);
console.log('BACKUP ok');

// 1) Remove ALL existing gate blocks first (idempotent)
let removed = 0;
const gateRe = /\n[ \t]*\/\/ \[ATONLY-FIX\] final gate[^\n]*\n[ \t]*\{[\s\S]*?\n[ \t]*\}\n/g;
while (gateRe.test(src)) {
  src = src.replace(gateRe, '\n');
  removed++;
  if (removed > 10) break;
}
console.log('REMOVED existing gates: ' + removed);

// 2) Find the precise insertion point:
//    after `batchWindowMs: ...` block, right before `};` that closes next
const anchor = 'keywords: nextKeywords';
const aIdx = src.indexOf(anchor);
if (aIdx < 0) {
  console.log('MISS anchor');
  process.exit(1);
}

// from anchor, find the next occurrence of "\n          };\n"
const closeMark = '\n          };\n';
const cIdx = src.indexOf(closeMark, aIdx);
if (cIdx < 0) {
  console.log('MISS close after anchor');
  process.exit(1);
}
const insertAt = cIdx + closeMark.length;

const context = src.slice(aIdx, insertAt);
console.log('CONTEXT LENGTH: ' + context.length);
console.log('CONTEXT TAIL: ' + JSON.stringify(context.slice(-120)));

const gate = [
  "",
  "          // [ATONLY-FIX] final gate: enforce at-mention only regardless of model input",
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

src = src.slice(0, insertAt) + gate + src.slice(insertAt);
fs.writeFileSync(p, src, 'utf8');
console.log('INSERTED gate after next{} close');
console.log('WROTE');
