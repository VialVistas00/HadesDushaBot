/** Simulated bursts, no OneBot connection. Tests 30-day retention, bounded input
 * and retries; no measurements here are production latency estimates. */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';
import {createReviewer} from '../src/v3-review.js';
import {DAY,HOUR} from '../src/v3-ledger.js';
const root=fs.mkdtempSync(path.join(os.tmpdir(),'v3-soak-'));
let clock=Date.UTC(2026,2,1),asked=0,sent=0,number=0;
const opts={root,group:42,clock:()=>clock,schedule:false,canPromote:()=>false,
 lookup:()=>null,ask:async()=>{asked++;await new Promise(resolve=>setImmediate(resolve));
  return {related:true,answer:'【一代】飞盾出手后可以继续普攻。',evidence:{grounded:true,chars:14,retrieval:'fixture'}}}};
let review=createReviewer(opts);
const ask=(question,initial=null,id=++number)=>review.reply({question,initial,send:async()=>{sent++;return {ok:true,replyIds:[id+100000]}},
  event:{group_id:42,self_id:1,user_id:id+10,message_id:id,message_type:'group',message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]}});
try{
 const duplicate=await Promise.all(Array.from({length:40},()=>ask('盾三具体有什么用',null,1)));
 assert.equal(duplicate.filter(Boolean).length,1);number=1;
 const kb=await Promise.all(Array.from({length:48},()=>ask('盾三能继续普攻吗')));
 assert.equal(asked,1);assert.equal(kb.filter(x=>x.status==='sent').length,48);
 assert.equal(review.serviceStatus().running,0);
 const start=performance.now();
 for(let i=0;i<3400;i++){
   clock+=20000;
   const t=await ask('群文件弓2怎么配','群攻略 · 哈1 · 弓2\n群友给出的起手是用普攻标记，再用特攻集火。');
   assert.equal(t.status,'sent');
   if(i%100===0)review.store.flush();
 }
 const elapsed=performance.now()-start;
 assert.equal(sent,3449);const file=path.join(review.store.folder,'state.json');
 review.close();const size=fs.statSync(file).size;
 const state=JSON.parse(fs.readFileSync(file,'utf8'));
 assert.equal(state.turns.length,3000);
 assert.equal(new Set(state.turns.map(t=>t.id)).size,3000);
 assert.ok(!fs.readFileSync(file,'utf8').includes('群友给出的起手'));
 review=createReviewer(opts);
 assert.equal(review.store.snapshot().day.total,3000);
 clock+=31*DAY;
 const fresh=review.store.audit();
 assert.equal(fresh.week.total,0);
 assert.equal(JSON.parse(fs.readFileSync(file,'utf8')).turns.length,0);
 console.log({simulatedDeliveries:sent,duplicateEvents:39,coalescedRequests:47,turnsKept:state.turns.length,size,
   processingMs:Math.round(elapsed),afterExpiry:fresh.week.total});
}finally{review.close();fs.rmSync(root,{recursive:true,force:true})}
