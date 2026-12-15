// Move the misplaced [ATONLY-FIX] gate from line ~4582 into the correct
// spot right after `const next = {...};` inside qq_set_wake_config handling.
const fs = require('fs');
const p = 'C:\\qq-bridge\\src\\bridge.js';
let src = fs.readFileSync(p, 'utf8');

const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
fs.copyFileSync(p, p + '.bak-move-' + stamp);
console.log('BACKUP ok');

// --- Step 1: remove the misplaced block ---
const bad = [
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

if (src.includes(bad)) {
  src = src.replace(bad, '\n');
  console.log('REMOVED misplaced gate');
} else {
  console.log('MISS remove - trying loose');
  // loose: remove between the marker comment and the ownerQQ comment
  const re = /\n\s*\/\/ \[ATONLY-FIX\] final gate[\s\S]*?\n\s*\}\n(?=\s*\/\/ 管理员 QQ)/;
  if (re.test(src)) {
    src = src.replace(re, '\n');
    console.log('REMOVED misplaced gate (loose)');
  } else {
    console.log('MISS remove (loose)');
  }
}

// --- Step 2: insert gate right after the next-object close ---
// Target: the line `          };` that closes `const next = {`, followed by the diving comment.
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

// locate `const next = {` then the following `\n          };\n`
const startIdx = src.indexOf('const next = {');
if (startIdx < 0) {
  console.log('MISS const next');
  process.exit(1);
}
const closeMark = '\n          };\n';
const closeIdx = src.indexOf(closeMark, startIdx);
if (closeIdx < 0) {
  console.log('MISS close brace');
  process.exit(1);
}

// Ensure this close belongs to `next` and is followed by the diving comment
const after = src.slice(closeIdx + closeMark.length, closeIdx + closeMark.length + 80);
if (!after.includes('从 active 切回 diving')) {
  console.log('WARN unexpected context after close:');
  console.log(JSON.stringify(after));
}

const insertAt = closeIdx + closeMark.length;
src = src.slice(0, insertAt) + gate + src.slice(insertAt);
console.log('INSERTED gate at correct position');

fs.writeFileSync(p, src, 'utf8');
console.log('WROTE');
