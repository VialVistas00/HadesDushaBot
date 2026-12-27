import test from 'node:test';
import assert from 'node:assert/strict';
import {createReviewer} from './v3-review.js';
import {createEvidence} from './v3-evidence.js';
const card=(g,answer)=>({names:['神圣冲刺'],answer,sources:['ref'],game:'hades'+g,intent:'number'});
const proof=createEvidence([card(1,'初始伤害 10 点。'),card(2,'反弹窗口 0.175 秒。')]);
function harness(opts={}){
  let n=0,clock=1000;
  const sent=[],assessments=[],events=[];
  const rev=createReviewer({group:42,proof,clock:()=>clock,
    ledger:{preference:()=>null,record:x=>events.push(x),feedback(){},assess:(id,l)=>assessments.push([id,l])},
    lookup:()=>null,ask:async()=>({related:false}),...opts});
  const turn=async(q,user=10,ref=null,initial=null)=>{
    const event={group_id:42,self_id:1,user_id:user,message_id:++n,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
    if(ref)event.message.unshift({type:'reply',data:{id:ref}});
    const signal=rev.observe(event);
    return rev.reply({question:q,event,signal,initial,send:async a=>{sent.push(a);return {ok:true,replyIds:[100+n]}}});
  };
  return {turn,sent,rev,events,assessments,advance:t=>clock+=t};
}
test('version follow-up rechecks the same named card, with no crossover of numbers',async()=>{
  const h=harness();
  await h.turn('哈1神圣冲刺伤害是多少');
  assert.match(h.sent[0],/10 点/);
  await h.turn('那二代呢？');
  assert.match(h.sent[1],/0\.175/);assert.doesNotMatch(h.sent[1],/10 点/);
  await h.turn('依据呢？',10,102);
  assert.match(h.sent[2],/资料卡/);
  assert.equal(await h.turn('依据呢？',11,102),null);
  h.advance(180001);
  assert.equal(await h.turn('依据呢？',10,102),null);
});
test('request to change approach can use a different source with isolated context',async()=>{
  const h=harness({lookup:(route,q,i)=>route==='experience'?'群友实战经验 · '+i.weapon+' 推荐酒特攻':null});
  await h.turn('弓二怎么玩',10,null,'群攻略 · 哈1 弓2 优先物理特攻');
  await h.turn('换个思路',10,101);
  assert.match(h.sent[1],/酒特攻/);
  assert.equal(h.events[1].source,'experience');
  assert.equal(await h.turn('换个思路',11,101),null);
});
test('an advisory vote only follows a successful group reply and is never delivered back to users',async()=>{
  const h=harness({judge:async()=> 'off_topic'});
  const r=await h.turn('哈1神圣冲刺伤害是多少');
  await h.rev.drain();
  assert.equal(h.sent.length,1);assert.equal(h.assessments.length,1);
  assert.deepEqual(h.assessments[0],[r.id,'off_topic']);
  assert.doesNotMatch(h.sent[0],/off_topic/);
});
test('model outage does not replace an answer or log exception text',async()=>{
  const log=[];
  const h=harness({judge:async()=>{throw Error('private')},logger:k=>log.push(k)});
  await h.turn('哈1神圣冲刺伤害是多少');
  await h.rev.drain();
  assert.equal(h.sent.length,1);assert.deepEqual(log,['utility_review_failed']);
});
