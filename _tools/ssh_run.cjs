#!/usr/bin/env node
/**
 * 简易 SSH 执行器：支持密码或密钥登录，执行一条命令并回显输出。
 * 用法: node ssh_run.cjs <host> <user> <password|-> <keyPath|-> "<command>"
 */
const { Client } = require('ssh2');

const [, , host, user, password, keyPath, command] = process.argv;
if (!host || !user || !command) {
  console.error('usage: node ssh_run.cjs <host> <user> <password|-> <keyPath|-> "<command>"');
  process.exit(2);
}

const conn = new Client();
let out = '';
let err = '';
conn.on('ready', () => {
  conn.exec(command, (e, stream) => {
    if (e) { console.error('EXEC_ERR ' + e.message); conn.end(); process.exit(1); }
    stream.on('data', (d) => { out += d.toString('utf8'); });
    stream.stderr.on('data', (d) => { err += d.toString('utf8'); });
    stream.on('close', (code) => {
      process.stdout.write(out);
      if (err) process.stderr.write('\n[STDERR]\n' + err);
      process.stdout.write('\n[EXIT ' + code + ']\n');
      conn.end();
    });
  });
}).on('error', (e) => {
  console.error('SSH_ERR ' + e.message);
  process.exit(1);
}).connect({
  host,
  port: 22,
  username: user,
  password: password === '-' ? undefined : password,
  privateKey: keyPath && keyPath !== '-' ? require('fs').readFileSync(keyPath) : undefined,
  readyTimeout: 20000,
  tryKeyboard: true,
});
