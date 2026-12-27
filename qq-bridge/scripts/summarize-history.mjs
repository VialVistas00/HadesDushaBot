import fs from 'node:fs';
import {extractHistory} from '../src/hades-history.js';
const dir=new URL('../state/history-local/',import.meta.url);
const result=extractHistory(JSON.parse(fs.readFileSync(new URL('scan.json',dir),'utf8')));
const file=new URL('summary.json',dir);
fs.writeFileSync(new URL('summary.tmp',dir),JSON.stringify(result));
fs.renameSync(new URL('summary.tmp',dir),file);
console.log(result.messages,result.mentions,result.edges.length,result.edges.slice(0,3));
