#!/usr/bin/env node
/**
 * 远程执行本地脚本文件：把本地 .sh 推上去再跑，避免多层引号转义。
 * 用法: node ssh_push.sh <host> <user> <password|-> <localScript> [remotePath]
 */
const { Client } = require('ssh2');
const fs = require('fs');
const path = require('path');

const [, , host, user, password, localScript, remotePathArg] = process.argv;
if (!host || !user || !localScript) {
  console.error('usage: node ssh_push.js <host> <user> <password|-> <localScript> [remotePath]');
  process.exit(2);
}
const body = fs.readFileSync(localScript, 'utf8').replace(/\r\n/g, '\n');
const remotePath = remotePathArg || '/tmp/' + path.basename(localScript);
const b64 = Buffer.from(body, 'utf8').toString('base64');

const conn = new Client();
conn.on('ready', () => {
  const cmd = `printf '%s' '${b64}' | base64 -d > ${remotePath} && chmod +x ${remotePath} && bash ${remotePath}`;
  conn.exec(cmd, (e, stream) => {
    if (e) { console.error('EXEC_ERR ' + e.message); conn.end(); process.exit(1); }
    stream.on('data', (d) => process.stdout.write(d));
    stream.stderr.on('data', (d) => process.stderr.write(d));
    stream.on('close', (code) => {
      process.stdout.write(`\n[EXIT ${code}]\n`);
      conn.end();
    });
  });
}).on('error', (e) => { console.error('SSH_ERR ' + e.message); process.exit(1); })
  .connect({ host, port: 22, username: user, password: password === '-' ? undefined : password, readyTimeout: 20000 });
