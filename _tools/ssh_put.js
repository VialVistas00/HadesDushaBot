#!/usr/bin/env node
/**
 * 上传本地文件到服务器（分块 base64，支持大文件）。
 * 用法: node ssh_put.js <host> <user> <password> <localFile> <remotePath>
 */
const { Client } = require('ssh2');
const fs = require('fs');
const path = require('path');

const [, , host, user, password, localFile, remotePath] = process.argv;
if (!localFile || !remotePath) {
  console.error('usage: node ssh_put.js <host> <user> <password> <localFile> <remotePath>');
  process.exit(2);
}

const data = fs.readFileSync(localFile);
const total = data.length;
const CHUNK = 512 * 1024;
const name = path.basename(localFile);

const conn = new Client();
conn.on('ready', async () => {
  const run = (cmd, input) =>
    new Promise((resolve, reject) => {
      conn.exec(cmd, (e, stream) => {
        if (e) return reject(e);
        let out = '', err = '';
        stream.on('data', (d) => (out += d.toString()));
        stream.stderr.on('data', (d) => (err += d.toString()));
        stream.on('close', (code) => resolve({ code, out, err }));
        if (input) stream.end(input);
        else stream.end();
      });
    });

  try {
    console.log(`上传 ${name} (${(total / 1024 / 1024).toFixed(1)} MB) -> ${remotePath}`);
    await run(`mkdir -p ${path.dirname(remotePath)} && rm -f ${remotePath}.part`);

    let sent = 0;
    for (let off = 0; off < total; off += CHUNK) {
      const slice = data.subarray(off, Math.min(off + CHUNK, total));
      const b64 = slice.toString('base64');
      const cmd = `printf '%s' '${b64}' | base64 -d >> ${remotePath}.part`;
      const r = await run(cmd);
      if (r.code !== 0) throw new Error(`chunk@${off} failed: ${r.err}`);
      sent += slice.length;
      if (off % (CHUNK * 20) === 0 || sent === total) {
        process.stdout.write(`\r  ${(sent / 1024 / 1024).toFixed(1)} / ${(total / 1024 / 1024).toFixed(1)} MB`);
      }
    }
    process.stdout.write('\n');

    const mv = await run(`mv -f ${remotePath}.part ${remotePath} && ls -l ${remotePath} && sha256sum ${remotePath}`);
    console.log(mv.out.trim());
    const crypto = require('crypto');
    const localHash = crypto.createHash('sha256').update(data).digest('hex');
    console.log('本地 sha256: ' + localHash);
    conn.end();
  } catch (err) {
    console.error('UPLOAD_ERR ' + err.message);
    conn.end();
    process.exit(1);
  }
}).on('error', (e) => { console.error('SSH_ERR ' + e.message); process.exit(1); })
  .connect({ host, port: 22, username: user, password, readyTimeout: 20000 });
