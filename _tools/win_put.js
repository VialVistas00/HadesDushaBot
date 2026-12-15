#!/usr/bin/env node
/**
 * Windows 目标机的文件上传器（走 PowerShell 写入，不依赖 SCP/SFTP 服务）。
 * 用法: node win_put.js <host> <user> <password> <localFile> <remotePath>
 *
 * 原理：把文件切成 base64 块，通过 exec 调 PowerShell 的
 *       [IO.File]::WriteAllBytes 追加写入，最后校验 SHA256。
 */
const { Client } = require('ssh2');
const fs = require('fs');
const crypto = require('crypto');
const path = require('path');

const [, , host, user, password, localFile, remotePath] = process.argv;
if (!localFile || !remotePath) {
  console.error('usage: node win_put.js <host> <user> <password> <localFile> <remotePath>');
  process.exit(2);
}

const data = fs.readFileSync(localFile);
const total = data.length;
const sha256 = crypto.createHash('sha256').update(data).digest('hex');
// base64 每块 96KB 原始字节，转成 base64 约 128KB 命令行，安全
const CHUNK = 96 * 1024;

const conn = new Client();

function run(cmd, input) {
  return new Promise((resolve, reject) => {
    conn.exec(cmd, (e, stream) => {
      if (e) return reject(e);
      let out = '', err = '';
      stream.on('data', (d) => (out += d.toString('utf8')));
      stream.stderr.on('data', (d) => (err += d.toString('utf8')));
      stream.on('close', (code) => resolve({ code, out, err }));
      if (input) stream.end(input);
      else stream.end();
    });
  });
}

/** 安全的 PowerShell 单引号字符串 */
function psStr(s) {
  return "'" + String(s).replace(/'/g, "''") + "'";
}

conn.on('ready', async () => {
  try {
    console.log(`上传 ${path.basename(localFile)} (${(total / 1024).toFixed(1)} KB) -> ${remotePath}`);

    // 确保父目录存在
    const dir = path.dirname(remotePath);
    await run(`powershell -NoProfile -Command "New-Item -ItemType Directory -Force -Path ${psStr(dir)} | Out-Null"`);

    // 清空/创建目标文件
    await run(`powershell -NoProfile -Command "[IO.File]::WriteAllBytes(${psStr(remotePath)}, [byte[]]@())"`);

    let sent = 0;
    for (let off = 0; off < total; off += CHUNK) {
      const slice = data.subarray(off, Math.min(off + CHUNK, total));
      const b64 = slice.toString('base64');
      // 分块也可能超长，再拆成多段 base64 拼接写入
      const SEG = 30 * 1024; // 每段 30KB base64
      for (let p = 0; p < b64.length; p += SEG) {
        const part = b64.slice(p, Math.min(p + SEG, b64.length));
        // .NET Framework 没有 AppendAllBytes，用 FileStream 追加
        const ps = `powershell -NoProfile -Command "$b=[Convert]::FromBase64String(${psStr(part)}); $fs=[IO.File]::Open(${psStr(remotePath)},[IO.FileMode]::Append,[IO.FileAccess]::Write); $fs.Write($b,0,$b.Length); $fs.Close()"`;
        const r = await run(ps);
        if (r.code !== 0) throw new Error(`chunk@${off}+${p} failed: ${r.err}`);
      }
      sent += slice.length;
      process.stdout.write(`\r  ${(sent / 1024).toFixed(0)} / ${(total / 1024).toFixed(0)} KB`);
    }
    process.stdout.write('\n');

    // 校验大小与哈希
    const check = await run(
      `powershell -NoProfile -Command "$f=${psStr(remotePath)}; $h=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLower(); $s=(Get-Item -LiteralPath $f).Length; Write-Output \"SIZE=$s\"; Write-Output \"SHA=$h\""`
    );
    console.log('  远端:', check.out.trim().split(/\r?\n/).join(' | '));
    console.log('  本地: SIZE=' + total + ' | SHA=' + sha256);
    const ok = check.out.includes('SHA=' + sha256);
    console.log(ok ? '  ✅ 校验通过' : '  ❌ 哈希不一致');
    conn.end();
    process.exit(ok ? 0 : 1);
  } catch (err) {
    console.error('  失败:', err.message);
    conn.end();
    process.exit(1);
  }
}).on('error', (e) => {
  console.error('SSH_ERR', e.message);
  process.exit(1);
}).connect({
  host, port: 22, username: user, password, readyTimeout: 25000,
});
