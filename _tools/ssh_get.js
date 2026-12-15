#!/usr/bin/env node
/**
 * SFTP 下载文件。
 * 用法: node ssh_get.js <host> <user> <password> <remotePath> <localFile>
 */
const { Client } = require('ssh2');
const fs = require('fs');

const [, , host, user, password, remotePath, localFile] = process.argv;
const conn = new Client();
conn.on('ready', () => {
  conn.sftp((err, sftp) => {
    if (err) { console.error('SFTP_ERR ' + err.message); conn.end(); return; }
    sftp.fastGet(remotePath, localFile, (e) => {
      if (e) { console.error('GET_ERR ' + e.message); conn.end(); process.exit(1); }
      console.log('OK -> ' + localFile + ' (' + fs.statSync(localFile).size + ' bytes)');
      conn.end();
    });
  });
}).on('error', (e) => { console.error('SSH_ERR ' + e.message); process.exit(1); })
  .connect({ host, port: 22, username: user, password, readyTimeout: 20000 });
