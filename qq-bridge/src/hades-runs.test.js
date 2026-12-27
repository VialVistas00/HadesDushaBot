import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {brain} from './hades-brain.js';
import {topic,tips} from './hades-learning.js';
import {loadRuns} from './hades-runs.js';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-runs-'));
const root=path.join(dir,'brain-v2');
fs.mkdirSync(root);
const pack=path.join(root,'runs-42.json');
if(process.argv[2])fs.copyFileSync(process.argv[2],pack);
else {
  const runs=Array.from({length:86},(_,i)=>({game:i<62?1:2,level:i<3?64:0,time:'20:00.00',weapon:i<3?'盾3':'',aspect:'',boons:'',mirror:i<3?'封镜12':'',pact:''}));
  Object.assign(runs[3],{weapon:'弓4',level:60,boons:'双箭并进'});
  Object.assign(runs[4],{weapon:'炮4',level:60,boons:'心碎乱舞'});
  Object.assign(runs[5],{weapon:'拳3',level:60,boons:'无影长拳'});
  Object.assign(runs[62],{level:18,pact:'尖牙'});
  fs.writeFileSync(pack,JSON.stringify({schema:25,runs}));
}
const list=loadRuns(root,'42');
assert.equal(list.length,86);
assert.equal(loadRuns(root,'43').length,0);
const learn=brain(dir,'42',topic,tips,s=>/弓|盾/.test(s),async()=>[]);
const ask=(text,g=42,at=true)=>learn({group_id:g,user_id:1,self_id:99,message:[{type:'text',data:{text}},...(at?[{type:'at',data:{qq:99}}]:[])]});
for(const [q,k] of [['盾三64热通关截图','匹配 3 局'],['盾3 64热镜子怎么点的？看截图','封镜12'],['弓4 60热通关配置','双箭并进'],['哈2通关记录','匹配 24 局'],['哈1通关截图','匹配 62 局'],['哈2 18恐惧誓约截图','尖牙'],['群里炮4 60热通关截图','心碎乱舞'],['盾3 70热通关截图','没有符合条件'],['哈2镜子截图','没有符合条件'],['拳3 60热群友通关截图','无影长拳']]){
 const a=await ask(q);assert.ok(a?.includes(k),q+' '+a);
}
assert.equal(await ask('群友通关截图',43),null);
assert.equal(await ask('通关截图',42,false),null);
assert.equal(await ask('弓二怎么解锁'),null);
console.log('V2.5 OK',list.length,await ask('盾三64热通关截图镜子怎么点'));
