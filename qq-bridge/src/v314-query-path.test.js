import test from 'node:test';
import assert from 'node:assert/strict';
import {createReviewer} from './v3-review.js';
import {retryQuery,retryTurn} from './v314-query-path.js';
import {focusedAnswer} from './v313-routing.js';
import {evaluate} from './v3-quality.js';

function fixture(t){
 let seq=0,now=1000;
 const asked=[],replied=[],entries=[];
 const r=createReviewer({group:42,schedule:false,clock:()=>now,lookup:()=>null,
    ledger:{record:x=>entries.push(x),feedback(){},preference(){}},
    ask:async q=>{
     asked.push(q);
     const hit=(answer)=>({related:true,answer,evidence:{grounded:true,chars:answer.length,retrieval:'reviewed-query'}});
     if(q==='哈1 盾3 配装')return hit('盾3可以用特攻留住飞盾，再接近敌人从侧面攻击。');
     if(q==='二代杖3没蓝怎么办')return hit('【二代】杖3 · 摩墨斯形态 已经放出的Ω招式仍会生效，明光汇流等法阵消散后回复魔力。');
     if(q==='怎么在剧情上真正击败提丰')return hit('【二代】要在剧情上彻底击败提丰，需要施展魔物解离，拿到熵之后推进时间消逝。');
     if(q==='二代魔物解离的配方怎么解锁')return hit('【二代】先推进剧情和回家对话，魔物解离需要吉加罗斯和虚空之眼。');
     return {related:false};
    }});
 t.after(()=>r.close());
 const say=async(text,{user=8,quote,ok=true}={})=>{
   const event={group_id:42,user_id:user,self_id:2,message_id:++seq,message:[
     ...(quote?[{type:'reply',data:{id:quote}}]:[]),{type:'at',data:{qq:2}},{type:'text',data:{text}}]};
   const signal=r.observe(event);
   let answer='';
   const entry=await r.reply({question:text,event,signal,send:async a=>{answer=a;replied.push(a);return {ok,replyIds:[100+seq]}}});
   return {answer,entry};
 };
 return {say,asked,replied,entries,advance:ms=>{now+=ms}};
}
test('specific question cannot be projected to an unrelated build after a miss',async t=>{
 for(const q of ['盾3飞盾的旋转半径多大','盾3为什么不能挡住岩浆','请问一下盾3为什么不能挡住岩浆？']){
  const h=fixture(t);
  const {answer}=await h.say(q);
  assert.doesNotMatch(answer,/从侧面攻击/);
  assert.ok(h.asked.every(x=>/岩浆|半径/.test(x)),h.asked.join(','));
 }
 assert.equal(retryQuery('哈1战冲的面板'),'哈1利刃冲刺的面板');
 assert.equal(retryQuery('一代盾三雷特有冷却吗'),'一代盾三雷霆乱舞有冷却吗');
 assert.equal(retryQuery('视频里盾三雷特有冷却吗'),'');
});
test('follow-ups inherit the right property rather than a fixed dash mechanism',async t=>{
 const h=fixture(t);
 await h.say('战冲的数值');
 const grade=await h.say('那3级史诗呢');
 assert.match(grade.answer,/24/);
 const duration=await h.say('那持续多久');
 assert.match(duration.answer,/持续 1 秒/);
 assert.doesNotMatch(duration.answer,/反弹/);
 assert.deepEqual(h.asked,[]);
});
test('short, verified questions use a bounded context',async t=>{
 for(const [q,next,match] of [['杖3怎么玩','那没蓝呢',/明光汇流/],
   ['怎么在剧情上真正击败提丰','配方呢',/虚空之眼/]]){
   const h=fixture(t);await h.say(q);
   assert.match((await h.say(next)).answer,match);
 }
});
test('no cross-user, failed or stale context',async t=>{
 for(const mode of ['other','quotedOther','failed','old']){
  const h=fixture(t);await h.say('战冲的数值',{ok:mode!=='failed'});
  if(mode==='old')h.advance(180001);
  const follow=await h.say('那3级史诗呢',{user:mode==='other'||mode==='quotedOther'?12:8,quote:mode==='quotedOther'?101:0});
  assert.doesNotMatch(follow.answer,/利刃冲刺|24/);
 }
});
test('asking for detail does not discard a build or steal a new subject',async t=>{
 assert.equal(retryTurn('阿瑞斯之援效果详细一点'),false);
 const h=fixture(t);
 const first=await h.say('盾3雷特怎么玩');
 assert.match(first.answer,/雷特/);
 const next=await h.say('详细点');
 assert.match(next.answer,/雷特/);
 const shift=await h.say('阿瑞斯之援效果详细一点');
 assert.doesNotMatch(shift.answer,/雷特|飞盾/);
});
test('an unwanted main boon cannot return as the default suggestion',()=>{
 const q='哈2杖1不要光耀绝技的配装推荐';
 assert.equal(focusedAnswer(q),null);
 const bad=evaluate({question:q,answer:'【二代】杖1选光耀绝技，主打远程特技。',source:'guides'});
 assert.ok(bad.issues.includes('focus_mismatch'));
 assert.equal(focusedAnswer('哈2杖1配装缺蓝怎么办'),null);
});

test('service diagnostics expose counters, never user questions or raw rewrite output',async t=>{
 const {createLedger}=await import('./v3-ledger.js');
 const fs=await import('node:fs');
 const os=await import('node:os');
 const path=await import('node:path');
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'v314-routes-'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
 const store=createLedger(root,42,{schedule:false});
 const entry={at:Date.now(),status:'sent',topic:'机制',source:'fallback',key:'0.mechanic.general.topic'};
 store.record({...entry,id:'example-1',stages:['missing_field','verified','not_a_metric']});
 store.record({...entry,id:'example-2',stages:['user-private-marker','binding_rejected','constructor','__proto__']});
 const snap=store.audit();
 assert.deepEqual(snap.hour.modelPath,{verified:1,missing_field:1,binding_rejected:1});
 store.close();
 for(const f of ['state.json','report.json']){
  const payload=fs.readFileSync(path.join(store.folder,f),'utf8');
  assert.doesNotMatch(payload,/user-private-marker|not_a_metric|__proto__/);
 }
});

test('a complete correction replaces a negated target, not an ordinary comparison',async t=>{
 const h=fixture(t);
 const {answer}=await h.say('不是神圣冲刺，我问战冲一跳多少');
 assert.match(answer,/利刃冲刺/);assert.doesNotMatch(answer,/神圣冲刺/);
 const k=fixture(t);
 const result=await k.say('不是杖1，我问的是杖3怎么玩（详细点）');
 assert.match(result.answer,/摩墨斯/);
 const {explicitCorrection}=await import('./v314-query-path.js');
 for(const s of ['战冲和神圣冲刺有什么区别','是不是神圣冲刺，我问的是战冲','不是战冲，我问的是天气','不是一代战冲，我问神圣冲刺','我问的是战冲，不是慧冲'])assert.equal(explicitCorrection(s),'',s);
});

test('distinguish a matching mirror lock or story solution from a wrong-topic dash tip',()=>{
 const check=(question,answer)=>evaluate({question,answer,source:'kb',evidence:{grounded:true,chars:answer.length}});
 assert.equal(check('盾三64热的通关截图里镜子怎么点？','哈1 盾3 64热的案例显示封镜12，镜子天赋全禁。').verdict,'good');
 assert.equal(check('剧情上怎么真正击败提丰','先在坩埚施展魔物解离，接着再打一次提丰，战后拾取熵。').verdict,'good');
 assert.equal(check('杖3怎么玩，详细一点','敌人出招时用神圣冲刺，利用反弹效果。').verdict,'retry');
});
