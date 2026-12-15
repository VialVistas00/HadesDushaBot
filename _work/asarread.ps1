$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\mcpclient-readme.txt"

$asar = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\app.asar"

# 用 DSH 自己的能力解 asar 不方便，改用 node 读 asar 里的 package.json
$js = @'
const fs = require('fs');
const path = process.argv[2];
// 简易 asar 读取：asar 是 header(pickle) + 文件数据
const buf = fs.readFileSync(path);
const headerSizeBuf = buf.slice(12, 16);
const headerSize = headerSizeBuf.readUInt32LE(0);
const headerJsonLen = buf.readUInt32LE(4);
const headerStr = buf.slice(16, 16 + headerJsonLen).toString('utf8');
let header;
try { header = JSON.parse(headerStr); } catch (e) { console.log('PARSE_FAIL'); process.exit(1); }

const baseOffset = 16 + headerJsonLen;
// 补齐到 4 字节
const pad = (4 - (headerJsonLen % 4)) % 4;
const dataOffset = 16 + headerSize;

function find(node, target, prefix) {
  if (!node.files) return null;
  for (const [name, child] of Object.entries(node.files)) {
    const p = prefix + '/' + name;
    if (name === target) return { path: p, node: child };
    const r = find(child, target, p);
    if (r) return r;
  }
  return null;
}

const hit = find(header, 'dsh-mcp-client', '');
if (hit) {
  console.log('FOUND_AT=' + hit.path);
  // 找它的 package.json
  const pj = hit.node.files && hit.node.files['package.json'];
  if (pj) {
    const start = dataOffset + Number(pj.offset);
    const content = buf.slice(start, start + pj.size).toString('utf8');
    console.log('PKG=' + content);
  }
} else {
  console.log('NOT_FOUND');
}
'@
$js | Set-Content "C:\Users\HPCT\asarread.js" -Encoding UTF8

& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\asarread.js" $asar > $out 2>&1

if (Test-Path $out) {
    Get-Content $out -Raw -Encoding UTF8 | Select-Object -First 1 | ForEach-Object { Write-Output $_.Substring(0, [Math]::Min(600, $_.Length)) }
}
