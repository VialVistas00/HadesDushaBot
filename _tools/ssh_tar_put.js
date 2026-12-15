#!/usr/bin/env node
/**
 * 目录打包上传：tar.gz 打包后 sftp 上传。
 * 用法: node ssh_tar_put.js <host> <user> <password> <localDir> <remoteTar>
 */
const { Client } = require('ssh2');
const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

const [, , host, user, password, localDir, remoteTar] = process.argv;
const tmp = path.join(os.tmpdir(), `pack-${Date.now()}.tar.gz`);

console.log('打包 ' + localDir);
execSync(`tar -czf "${tmp}" -C "${path.dirname(localDir)}" "${path.basename(localDir)}"`, { stdio: 'inherit' });
const size = fs.statSync(tmp).size;
console.log(`包大小 ${(size / 1048576).toFixed(1)} MB`);

const conn = new Client();
conn.on('ready', () => {
  conn.sftp((err, sftp) => {
    if (err) { console.error('SFTP_ERR ' + err.message); conn.end(); return; }
    sftp.fastPut(tmp, remoteTar, (e) => {
      fs.unlinkSync(tmp);
      if (e) { console.error('PUT_ERR ' + e.message); conn.end(); process.exit(1); }
      console.log('上传完成: ' + remoteTar);
      conn.exec(`mkdir -p /tmp && ls -lh ${remoteTar}`, (e2, st) => {
        if (e2) { conn.end(); return; }
        st.on('data', (d) => process.stdout.write(d.toString()));
        st.on('close', () => conn.end());
      });
    });
  });
}).on('error', (e) => { console.error('SSH_ERR ' + e.message); process.exit(1); })
  .connect({ host, port: 22, username: user, password, readyTimeout: 20000 });
