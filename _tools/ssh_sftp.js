#!/usr/bin/env node
/**
 * SFTP 上传（分块写入，支持断点续传）。
 * 用法: node ssh_sftp.js <host> <user> <password> <localFile> <remotePath>
 */
const { Client } = require('ssh2');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const [, , host, user, password, localFile, remotePath] = process.argv;
if (!localFile || !remotePath) {
  console.error('usage: node ssh_sftp.js <host> <user> <password> <localFile> <remotePath>');
  process.exit(2);
}

const name = path.basename(localFile);
const localSize = fs.statSync(localFile).size;
const localHash = crypto.createHash('sha256').update(fs.readFileSync(localFile)).digest('hex');

const conn = new Client();
conn.on('ready', () => {
  conn.sftp((err, sftp) => {
    if (err) { console.error('SFTP_ERR ' + err.message); conn.end(); return; }

    let remoteSize = 0;
    try { remoteSize = sftp.statSync(remotePath + '.part').size; } catch {}

    console.log(`上传 ${name}  ${(localSize / 1048576).toFixed(1)} MB  (从 ${(remoteSize / 1048576).toFixed(1)} MB 续传)`);

    const rs = fs.createReadStream(localFile, { start: remoteSize, highWaterMark: 512 * 1024 });
    const ws = sftp.createWriteStream(remotePath + '.part', {
      flags: remoteSize > 0 ? 'r+' : 'w',
      start: remoteSize,
      autoClose: false,
    });

    let sent = remoteSize;
    rs.on('data', (chunk) => {
      sent += chunk.length;
      const pct = ((sent / localSize) * 100).toFixed(1);
      process.stdout.write(`\r  ${(sent / 1048576).toFixed(1)} / ${(localSize / 1048576).toFixed(1)} MB  ${pct}%   `);
    });

    ws.on('close', () => {
      process.stdout.write('\n');
      sftp.rename(remotePath + '.part', remotePath, (e) => {
        if (e) { console.error('RENAME_ERR ' + e.message); conn.end(); process.exit(1); }
        console.log('远端完成: ' + remotePath);
        console.log('本地 sha256: ' + localHash);
        conn.exec(`sha256sum ${remotePath} && ls -l ${remotePath}`, (e2, st) => {
          if (e2) { conn.end(); return; }
          st.on('data', (d) => process.stdout.write(d.toString()));
          st.on('close', () => conn.end());
        });
      });
    });

    ws.on('error', (e) => { console.error('\nWRITE_ERR ' + e.message); conn.end(); process.exit(1); });
    rs.on('error', (e) => { console.error('\nREAD_ERR ' + e.message); conn.end(); process.exit(1); });
    rs.pipe(ws);
  });
}).on('error', (e) => { console.error('SSH_ERR ' + e.message); process.exit(1); })
  .connect({ host, port: 22, username: user, password, readyTimeout: 20000 });
