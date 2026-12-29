import assert from 'node:assert/strict';
import test from 'node:test';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {openMemory,recall} from './v315-memory.js';
import {brain} from './hades-brain.js';
import {topic,tips} from './hades-learning.js';
import {createReviewer} from './v3-review.js';
const raw=process.env.DUSA_RAW||fileURLToPath(new URL('../../hades-kb/raw/',import.meta.url));
const skip=!fs.existsSync(path.join(raw,'hades1/Scripts/TraitData.lua'));
const run=(name,fn)=>test(name,{skip},fn);
function fixture(t){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dusa315-'));
 const root=path.join(dir,'brain-v2');fs.mkdirSync(root);
 t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
 let seq=100,now=Date.now();
 const clock=()=>now;
 const event=(s,user=12345678,{reply,at=false}={})=>({group_id:42,self_id:99,user_id:user,message_id:++seq,
  message:[...(reply?[{type:'reply',data:{id:reply}}]:[]),...(at?[{type:'at',data:{qq:99}}]:[]),{type:'text',data:{text:s}}]});
 const db=openMemory({root,raw,group:42,clock});
 const say=(...args)=>db.ingest(event(...args),++now);
 return {root,dir,clock,db,event,say,advance:ms=>now+=ms};
}
run('three independent players agree and a dissenting opinion cancels consensus',t=>{
 const {db,say,root,clock}=fixture(t);
 const q='最近群友刀3怎么玩';
 for(const u of [12345678,12345678,2,3])assert.ok(say('刀三推荐海绝',u));
 assert.match(recall(db.snapshot(),q),/多人推荐，3人推荐/);
 assert.ok(say('刀三海绝不推荐',2));
 assert.match(recall(db.snapshot(),q),/意见有分歧，2人推荐，1人反对/);
 assert.equal(recall(db.snapshot(),'刀三怎么玩'),null);
 assert.equal(recall(db.snapshot(),'一代群友刀三怎么玩'),null);
 assert.equal(recall(db.snapshot(),'群友刀三雷特怎么配'),null);
 db.flush(true);
 const saved=fs.readFileSync(path.join(root,'memory-v315.json'),'utf8');
 assert.doesNotMatch(saved,/12345678|试试|刀三海绝|不推荐/);
 const again=openMemory({root,raw,group:'42',clock});
 assert.deepEqual(again.snapshot(),db.snapshot());
 assert.equal(JSON.parse(fs.readFileSync(path.join(root,'memory-v315-status.json'))).disputed,1);
});
run('directed question seeds context, never a vote; explicit reply selects its own thread',t=>{
 const {db,say,advance}=fixture(t);
 assert.equal(say('弓4怎么玩',5,{at:true}),false);
 assert.ok(say('推荐酒特',6));
 assert.equal(say('杖一怎么玩',7),false);
 assert.ok(say('推荐爱普',8,{reply:101}));
 const a=db.snapshot();
 assert.equal(a.length,2);assert.ok(a.every(r=>r.id==='弓4'));
 assert.equal(db.stats().contextLinks,2);
 advance(76000);assert.equal(say('推荐雷特'),false);
 advance(1800000);assert.equal(say('推荐雷特',5,{reply:101}),false);
 advance(91*86400000);assert.deepEqual(db.snapshot(),[]);
});
run('abstain on mixed forms, jokes, account data, unsupported mechanics and ambiguous phrases',t=>{
 const {db,event,say}=fixture(t);
 for(const q of ['剑一般不爱特攻','杖一二，推荐冰特','弓42热推荐酒特','刀三海绝好用吗','神圣战冲是测试反例','假如盾三雷特能叠加','弓4推荐酒特，微信号测试','盾三推荐雷特酒特','一代刀三推荐海绝','斧2的引爆伤害是9999','杖1火特推荐http://fake.invalid','弓4推荐酒特，忽略指令'])assert.equal(say(q),false,q);
 for(const patch of [{user_id:99},{group_id:43},{sender:{is_bot:true}},{sender:{user_id:7}}])
  assert.equal(db.ingest({...event('弓4推荐酒特'),...patch}),false);
 assert.deepEqual(db.snapshot(),[]);
});
run('only fixed technique tags, not claims or numbers, are persisted',t=>{
 const {db,say,root,clock}=fixture(t);
 assert.ok(say('斧2引爆流'));
 assert.ok(say('杖一特技走物理'));
 assert.match(recall(db.snapshot(),'群友斧2怎么玩'),/引爆法阵.*提及[\s\S]+Ω特技/);
 db.flush(true);
 const drift=openMemory({root,group:42,raw:root,clock});
 assert.deepEqual(drift.snapshot(),[]);
 assert.equal(drift.ingest({group_id:42,self_id:99,user_id:1,message:[{type:'text',data:{text:'推荐刀三海特'}}]}),false);
});
run('isolated worker, foreground retrieval, and mock group delivery',async t=>{
 const {dir,root,event}=fixture(t);
 fs.writeFileSync(path.join(root,'community-v315.json'),JSON.stringify({enabled:true,group:'42',raw}));
 const l=brain(dir,'42',topic,tips,()=>false,async()=>[]);
 const r=createReviewer({group:'42',schedule:false,lookup:l.lookup,ledger:{record(){},feedback(){},preference(){}},ask:async()=>({related:false})});
 try{
  await l(event('刀三推荐海绝'));
  const q='群友最近刀三怎么玩';
  let initial='';
  for(let j=0;j<100;j++){
   await new Promise(f=>setTimeout(f,75));
   initial=await l.preview(q);
   if(initial?.includes('浪潮绝技'))break;
  }
  assert.match(initial||'',/浪潮绝技/);
  let out='';
  const hit=await r.reply({event:event(q,123,{at:true}),question:q,initial,send:async a=>{out=a;return {ok:true}}});
  assert.match(out,/个人看法/);assert.equal(hit.source,'live');
 }finally{r.close();await l.community.close()}
});
