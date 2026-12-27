/**
 * Isolated multi-day rehearsal. Run against a local snapshot. The clock, feedback,
 * injected failed answers and message receipts are synthetic. Nothing is sent.
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createReviewer} from '../src/v3-review.js';
import {policyKey,HOUR,DAY} from '../src/v3-ledger.js';
import {parseIntent} from '../src/v3-intent.js';
import {screenPolicies} from '../src/v3-gate.js';
import {regressionBrain} from './v3-regression.mjs';

const state=process.argv[2]||'state';
const folder=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-drill-'));
const {learner,close}=regressionBrain(state);
const output={};
let now=Date.UTC(2026,0,1,11),seq=0;
const key=policyKey(parseIntent('盾三怎么玩'));
const allowed=await screenPolicies({preview:learner.preview,lookup:learner.lookup});
assert.ok(allowed.approved.includes(key+':experience'));
let guideUnavailable=false;
const opts={root:folder,group:42,schedule:false,clock:()=>now,
  canPromote:(k,r)=>allowed.approved.includes(k+':'+r),lookup:(route,...args)=>guideUnavailable&&route==='guides'?null:learner.lookup(route,...args),
  ask:async()=>({related:false})};
let review=createReviewer(opts);
async function turn(q,initial,user=2){
  const n=++seq;
  const event={group_id:42,user_id:user,self_id:1,message_id:n,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
  const entry=await review.reply({event,question:q,initial,send:async()=>({ok:true,replyIds:[1000+n]})});
  assert.equal(entry?.status,'sent');return entry;
}
function correction(n){
  const e={group_id:42,user_id:44,self_id:1,message_id:++seq,message:[{type:'reply',data:{id:1000+n}},{type:'text',data:{text:'答非所问'}}]};
  assert.equal(review.observe(e)?.kind,'negative');
  assert.equal(review.observe(e),null);
}
try {
  const base=await learner.preview('盾三怎么玩');
  assert.ok(base?.startsWith('群攻略'));
  output.before=(await turn('盾三怎么玩',base)).source;
  // Simulate three distinct prior turns where the stock guide was unusable.
  guideUnavailable=true;
  for(const [index,q] of ['弓二怎么玩','炮二怎么玩','剑四怎么玩'].entries()){
    now+=HOUR;
    const rec=await turn(q,'群攻略 · 暂时没查到对应条目。',index+20);
    assert.equal(rec.source,'experience');
    assert.equal(rec.improved,true);
  }
  guideUnavailable=false;
  now+=3*HOUR;
  const snapshot=review.store.audit();
  assert.equal(snapshot.changes[0].why,'passed_replay');
  output.test=snapshot.changes[0].test;
  review.close();review=createReviewer(opts);
  const after=await turn('盾三怎么玩',base);
  output.afterRestart=after.source;
  assert.equal(after.source,'experience');
  correction(seq);
  const still=review.store.preference(key);
  assert.ok(still);
  now+=HOUR;
  const next=await turn('盾三怎么玩',base);
  correction(seq);
  assert.equal(review.store.preference(key),null);
  const last=review.store.snapshot().changes.at(-1);
  assert.equal(last.why,'regression');
  output.rollback=last.why;
  output.restored=(await turn('盾三怎么玩',base)).source;
  assert.equal(output.restored,output.before);
  now+=DAY;
  review.store.audit();assert.equal(review.store.preference(key),null);
  output.cooldown=true;
  console.log(JSON.stringify(output));
}finally{
  review.close();close();
  fs.rmSync(folder,{recursive:true,force:true});
}
