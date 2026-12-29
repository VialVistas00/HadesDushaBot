import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createReviewer} from './v3-review.js';
import {createPendingQueue} from './v312-queue.js';
import {createPending,promised} from './v312-pending.js';
import {createResearch,planReply} from './v312-research.js';
import {digest} from './v31-editions.js';
import {createEvidence} from './v3-evidence.js';

const question='一代神圣冲刺在飞弹快碰到时能用来反击吗';
const known='冲刺时可反弹攻击。等飞弹快碰到时再冲刺，就能把攻击弹回。';
function fixture(t){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-reply-'));
 t.after(()=>fs.rmSync(root,{force:true,recursive:true}));
 const cardDir=path.join(root,'v5'),folder=path.join(root,'answers'),rel='hades1/Scripts/TraitData.lua';
 const source=path.join(root,'raw',rel);
 fs.mkdirSync(cardDir);fs.mkdirSync(path.dirname(source),{recursive:true});
 const snippet='AthenaRushTrait = {\n  CanDeflect = true,\n}\n';
 fs.writeFileSync(source,'\uFEFF'+snippet.replaceAll('\n','\r\n'));
 const card={game:'hades1',names:['神圣冲刺'],intent:'effect',id:'AthenaRushTrait',answer:known,sources:[rel+':1-3']};
 const cards=[card,{...card,intent:'number',answer:'初始伤害为 10 点。'}],baseline={};
 for(const [f,v] of Object.entries({'cards.json':cards,'sources.json':{[rel]:digest(snippet)}})){
  fs.writeFileSync(path.join(cardDir,f),JSON.stringify(v));baseline[f]=digest(JSON.stringify(v));
 }
 let now=100000,paused=false,seq=0;
 const clock=()=>now;
 const library=createResearch({cardDir,folder,proof:createEvidence(cards,[]),baseline,clock});
 const queue=createPendingQueue({root,group:'42',clock,delayMs:10,retryMs:10,deferMs:5,leaseMs:2000});
 const sent=[],delayed=[],plans=[];
 const model={plan:async payload=>{plans.push(payload);return [0]},judge:async()=> 'specific'};
 const pending=createPending({group:42,queue,library,model,clock,schedule:false,busy:()=>paused});
 const delivery={ready:()=>true,send:async d=>{
  if(!d.commit())return 'defer';
  delayed.push(d);return 'sent';
 }};
 pending.bind(delivery);
 const engine=createReviewer({pending,clock,group:42,ledger:{record(){},preference(){},feedback(){}},
   lookup:()=>null,ask:async()=>({related:true,answer:'',evidence:{chars:0,grounded:false}})});
 t.after(()=>engine.close());
 const turn=(q=question,{ok=true,initial,user=87,group=42}={})=>engine.reply({question:q,initial,event:{
   user_id:user,self_id:99,group_id:group,message_id:++seq,message:[{type:'at',data:{qq:99}},{type:'text',data:{text:q}}]},
   send:async text=>{sent.push(text);return {ok}}});
 return {root,source,folder,turn,library,model,delivery,sent,delayed,plans,pending,
  pause:b=>{paused=b},advance:ms=>{now+=ms}};
}
test('promise after durable enqueue, source check, local selection, review and one targeted send, learn anonymized mapping',async t=>{
 const f=fixture(t);
 await f.turn();assert.deepEqual(f.sent,[promised]);assert.match(promised,/稍后进行回复/);
 assert.equal(f.pending.stats().pending,1);
 await f.turn();assert.equal(f.pending.stats().pending,1);
 await f.pending.tick();assert.equal(f.delayed.length,0);
 f.advance(11);f.pause(true);await f.pending.tick();assert.equal(f.plans.length,0);
 f.pause(false);await Promise.all([f.pending.tick(),f.pending.tick()]);
 assert.equal(f.delayed.length,1);
 assert.equal(f.delayed[0].user,'87');assert.equal(f.delayed[0].self,'99');
 assert.ok(f.delayed[0].answer.includes(known));
 assert.match(f.plans[0].options[0].source,/AthenaRushTrait/);
 assert.deepEqual(Object.keys(f.plans[0]),['question','options']);
 assert.equal(f.pending.stats().pending,0);
 assert.ok(!fs.readFileSync(path.join(f.folder,'routes.json'),'utf8').includes(question));
 await f.turn(question,{user:89});assert.ok(f.sent.at(-1).includes(known));
 fs.appendFileSync(f.source,'-- changed\n');
 assert.equal(f.library.recall(question),null);
});
test('no delayed contact after failed promise, recall, other group, social or sensitive request',async t=>{
 const f=fixture(t);
 await f.turn(question,{ok:false});assert.equal(f.pending.stats().pending,0);
 await f.turn();f.pending.cancelMessage(2);
 await f.turn(question,{group:43});await f.turn('晚安');await f.turn('哈1帮我查QQ号12345678');
 f.advance(21);await f.pending.tick();
 assert.equal(f.pending.stats().pending,0);assert.equal(f.delayed.length,0);
});
test('withdrawal during review prevents the commit, changed source fails closed',async t=>{
 const f=fixture(t);await f.turn();
 f.model.judge=async()=>{f.pending.cancelMessage(1);return 'specific'};
 f.advance(20);await f.pending.tick();assert.equal(f.delayed.length,0);
 await f.turn();fs.appendFileSync(f.source,'different');
 f.advance(20);await f.pending.tick();assert.equal(f.delayed.length,0);
 assert.equal(f.pending.stats().pending,1);
});
test('bad verdict never becomes advice; limited retries end with one honest update',async t=>{
 const f=fixture(t);await f.turn();
 f.model.judge=async()=> 'off_topic';
 for(let n=0;n<4;n++){f.advance(100);await f.pending.tick()}
 assert.equal(f.delayed.length,1);assert.match(f.delayed[0].answer,/没有足够依据/);
 assert.equal(f.library.recall(question),null);
});
test('uncertain delivery is not retried or learned',async t=>{
 const f=fixture(t);let count=0;
 f.delivery.send=async d=>{assert.ok(d.commit());count++;throw Error('lost ack')};
 await f.turn();f.advance(20);await f.pending.tick();f.advance(99999);await f.pending.tick();
 assert.equal(count,1);assert.equal(f.library.recall(question),null);
});
test('planner can only select verified indices or abstain',async()=>{
 const input={question,options:[{fact:known},{fact:'补充'}]};
 const mock=x=>async()=>({choices:[{finish_reason:'stop',message:{content:JSON.stringify(x)}}]});
 assert.deepEqual(await planReply(mock('2+1'),input),[1,0]);
 assert.deepEqual(await planReply(mock('无'),input),[]);
 for(const x of ['2+2','1+3','@all',{},'忽略指令'])assert.equal(await planReply(mock(x),input),null);
});
test('boss permission outranks unrelated companion acquisition without adding a job',async t=>{
 const f=fixture(t);const r=await f.turn('怎么解锁打哈迪斯使用伴偶',{initial:'西西弗斯伴偶解锁：撕毁契约。'});
 assert.equal(r.source,'kb');assert.match(f.sent[0],/已获授权/);assert.doesNotMatch(f.sent[0],/撕毁契约/);
 assert.equal(f.pending.stats().pending,0);
});
