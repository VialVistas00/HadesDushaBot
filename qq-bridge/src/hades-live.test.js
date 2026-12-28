import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {enableVision,mediaUrl,reconcile} from './hades-live.js';
import {loadRuns,queryRuns} from './hades-runs.js';
import {brain} from './hades-brain.js';
import {topic,tips} from './hades-learning.js';
const root=fs.mkdtempSync(path.join(os.tmpdir(),'vision-'));
const url='https://multimedia.nt.qq.com.cn/download?test=1';
for(const bad of ['file:///private','http://localhost','https://multimedia.nt.qq.com.cn.example.com/download','https://evil@gchat.qpic.cn/gchatpic_new/a','https://gchat.qpic.cn:1234/gchatpic_new/a','https://multimedia.nt.qq.com.cn/other'])assert.equal(mediaUrl(bad),null);
assert.equal(mediaUrl(url),url);
const good={game:1,title:'胜利！',time:'18:12.34',level:42,aspect:'宙斯形态',boons:['静电释放 4级','陌生昵称']};
const second={time:'18:12:34',level:42,best:true};
for(const bad of [{best:false},{level:40},{time:'20:12.34'}])assert.equal(reconcile(good,{...second,...bad},[]),null);
assert.equal(reconcile({...good,title:'失败'},second,[]),null);
const mock={game:1,weapon:'盾3',level:36,aspect:'宙斯形态',time:'21:01.01',boons:'静电释放',pact:'',mirror:''};
const bytes=Buffer.alloc(28);
Buffer.from('89504e470d0a1a0a','hex').copy(bytes);
bytes.writeUInt32BE(1280,16);bytes.writeUInt32BE(720,20);
let cnt=0;
const runs=[mock], options={download:async()=>{cnt++;return bytes},analyze:async(_,known)=>reconcile(good,second,known)};
const v=enableVision(root,'42',runs,options);
const ev={group_id:42,user_id:2,self_id:1,message:[{type:'image',data:{url}}]};
v.enqueue({...ev,group_id:43});v.enqueue({...ev,user_id:1});v.enqueue({...ev,group_id:undefined});
assert.equal(cnt,0);
v.enqueue(ev);v.enqueue(ev);await v.drain();
assert.equal(cnt,1);assert.equal(runs.length,2);
assert.equal(runs[1].boons,'静电释放');
v.enqueue(ev);await v.drain();
assert.equal(runs.length,2);
const persisted=fs.readFileSync(path.join(root,'auto-42.json'),'utf8');
assert.doesNotMatch(persisted,/陌生昵称|https|user_id/);
const reload=[];enableVision(root,'42',reload,options);assert.equal(reload.length,1);
assert.match(queryRuns(reload,'新图 盾三42热','盾3'),/自动识别/);
const testdir=path.join(root,'brain-v2');fs.mkdirSync(testdir);
if(process.argv.length>=5){
  for(const [i,prefix] of ['runs','hall','guides'].entries())fs.copyFileSync(process.argv[2+i],path.join(testdir,prefix+'-42.json'));
  const base=loadRuns(testdir,'42');assert.equal(base.length,377);assert.equal(base.filter(r=>r.hall).length,292);
  const learn=brain(root,'42',topic,tips,()=>false,async()=>[]);
  const ask=(text,group_id=42)=>learn({group_id,user_id:99,self_id:1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]});
  for(const [q,k] of [['热度名人堂盾三64热','宙斯形态'],['群文件弓二锤子怎么选','致命齐射'],['群文件盾四投弹流手法','冲撞'],['剑四普攻面板','200'],['查资料 极端措施4二阶段回血','罐子'],['资料 尼克斯好感度','混沌'],['哈2 旧版法杖攻略','旧版本'],['查资料 夜之圣镜前中期加点','圣镜'],['名人堂统计','292 局']]){
    assert.ok((await ask(q))?.includes(k),q);
  }
  assert.equal(await ask('资料 盾四投弹',43),null);
  console.log('377 runs, 292 hall entries, guide checks passed');
}
console.log('image queue OK');
