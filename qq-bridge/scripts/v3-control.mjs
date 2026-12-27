/** File-based, local operator interface. Never opens a QQ connection. */
import {keyOf,ROUTES} from '../src/v3-ledger.js';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

export function reviewDirectory(state){
  const group=String(JSON.parse(fs.readFileSync(path.join(state,'hades-group.json'),'utf8').replace(/^\uFEFF/,'')));
  if(!/^\d+$/.test(group))throw Error('Invalid group');
  return path.join(state,'review-'+keyOf(group));
}
const load=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const ruleKey=/^[012]\.(?:build|guide|run|strategy)\.(?:level|general)\.(?:weapon|topic|panel|hammer|pact|mirror)$/;
export function inspect(state){
  const dir=reviewDirectory(state);
  const ledger=load(path.join(dir,'state.json'));
  const read=name=>{
    const f=path.join(dir,name+'.json');
    return fs.existsSync(f)?load(f):null;
  };
  const test=read('canary'),repeat=read('recheck');
  if(ledger?.schema!==3||!Number.isSafeInteger(ledger.version)||!Array.isArray(ledger.turns))throw Error('bad schema');
  const active=[];
  for(const [key,r] of Object.entries(ledger.rules||{})){
    if(!ruleKey.test(key)||!ROUTES.includes(r.route)||!Number.isSafeInteger(r.version)||!Number.isFinite(r.expires))continue;
    active.push({key,route:r.route,revision:r.version,expires:r.expires,authorized:test?.approved?.includes(key+':'+r.route)===true});
  }
  const number=n=>Number.isSafeInteger(n)&&n>=0?n:0;
  return {enabled:fs.existsSync(path.join(state,'review-enabled')),version:ledger.version,
    rows:ledger.turns.length,active,rollbackPending:fs.existsSync(path.join(dir,'rollback.json')),
    lastCheck:number(test?.at),cases:number(test?.cases),passed:number(test?.passed),
    checked:number(repeat?.checked),candidates:number(repeat?.withCandidate)};
}
export function requestRollback(state,key,version){
  if(!Number.isSafeInteger(version)||version<0||key!=='*'&&!ruleKey.test(key))throw Error('invalid parameters');
  const summary=inspect(state);
  if(version!==summary.version)throw Error('version changed');
  if(!summary.active.some(r=>key==='*'||key===r.key))throw Error('unknown rule');
  if(summary.rollbackPending)throw Error('already pending');
  const folder=reviewDirectory(state);
  const file=path.join(folder,'rollback.json');
  // Publish only complete requests, without replacing another operator's request.
  const tmp=path.join(folder,'pending-'+process.pid+'-'+Date.now()+'.tmp');
  fs.writeFileSync(tmp,JSON.stringify({version,key}),{flag:'wx',mode:0o600});
  try{fs.linkSync(tmp,file)}finally{fs.unlinkSync(tmp)}
  return {queued:true,version,key};
}
if(path.resolve(process.argv[1]||'')===fileURLToPath(import.meta.url)){
  const [command='status',root='state',key,rev]=process.argv.slice(2);
  try{
    if(!['status','rollback'].includes(command))throw Error();
    const report=command==='status'?inspect(root):requestRollback(root,key,Number(rev));
    console.log(JSON.stringify(report,null,2));
  }catch{console.error('无法完成操作。请核对 state 路径、策略名称和当前版本，确认没有其他待处理请求。');process.exitCode=1}
}
