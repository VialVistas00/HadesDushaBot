import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createReviewer} from './v3-review.js';
import {evaluate} from './v3-quality.js';
import {withFeedbackFooter,FEEDBACK_FOOTER} from './v313-footer.js';
import {createLedger} from './v3-ledger.js';
import {focusedAnswer} from './v313-routing.js';

function setup(t,overrides={}){
 const sent=[],stored=[],asks=[],votes=[];
 let n=0;
 const rev=createReviewer({group:42,lookup:()=>null,schedule:false,
  ledger:{record:r=>stored.push(r),preference:()=>null,feedback:v=>votes.push(v)},
  ask:async q=>{asks.push(q);return {related:true,answer:''}},...overrides});
 t.after(()=>rev.close());
 function event(q,user=7,quote){
  return {group_id:42,self_id:99,user_id:user,message_id:++n,message:[
   ...(quote?[{type:'reply',data:{id:quote}}]:[]),{type:'at',data:{qq:99}},{type:'text',data:{text:q}}]};
 }
 async function turn(question,initial,user=7){
  const e=event(question,user);
  const signal=rev.observe(e);
  const entry=await rev.reply({question,event:e,signal,initial,send:async a=>{
   sent.push(a);return {ok:true,replyIds:[-sent.length]};
  }});
  return {entry,answer:sent.at(-1)};
 }
 return {event,turn,sent,stored,asks,votes,rev};
}
const wrong=[
 ['手柄怎么玩盾 3','盾3推荐雷特攻和静电释放。',/手柄.*|摇杆/],
 ['用手柄，怎么玩盾 3','盾3推荐雷特攻。',/左摇杆/],
 ['杖1和2的构筑思路','杖1可以蓄力攻击再接特技。',/杖1.*光耀绝技[\s\S]*杖2.*冰雪之环/],
 ['哈2杖1有什么效果','杖1可以蓄力攻击再接特技。',/魔力上限/],
 ['除了盾3还有哪些能冲50热容易一点','群内通关截图 · 盾3 · 50热 · 雷霆乱舞',/盾4/],
 ['才华横溢流开局选哪个信物最好','巫咒每0.2秒造成50伤害。',/和煦光子/],
 ['如何解锁与 hades 的好感度','宙斯好感解锁需要完成预言。',/哈迪斯的好感锁/],
 ['如何解锁与哈迪斯的好感度锁','宙斯好感解锁需要完成预言。',/哈迪斯的好感锁/],
 ['hades2 战衣bd','漆黑战衣形态对比：黑1移动更快。',/黑1.*心动打击/],
 ['杖3怎么玩（详细点）','【实战建议】在战斗中使用神圣冲刺反弹攻击。',/摩墨斯/],
 ['怎么解锁打哈迪斯使用伴偶','西西弗斯伴偶解锁：撕毁契约。',/已获授权/],
 ['如何解锁对哈迪斯使用伴偶','西西弗斯伴偶解锁：撕毁契约。',/已获授权/],
 ['请告诉我3级史诗利刃冲刺的面板','一代剑1普攻20点，特攻50点。',/24/],
 ['比较一代各种冲刺祝福','盾4投弹要围绕海普发展。',/神圣冲刺.*海潮冲刺/],
 ['一代战冲的数值','神圣冲刺四个品质为10、12、14、16。',/利刃冲刺/]
];
for(const [q,bad,re] of wrong)test('V313 case '+q,async t=>{
 const old=evaluate({question:q,answer:bad,source:q.includes('杖1有什么')?'experience':'kb',evidence:{grounded:true,chars:100}});
 assert.ok(old.score<=40,JSON.stringify(old));
 const h=setup(t,{lookup(route,query,i){
   if(route!=='runs')return null;
   assert.deepEqual(i.exclude,['盾3']);assert.ok(!query.includes('盾3'));
   return '群内通关截图 · 匹配 3 局\n哈1 · 盾4 · 50热 · 15:12\n祝福/强化：激情四射';
 }});
 const {entry,answer}=await h.turn(q,bad);
 assert.match(answer,re);assert.equal(entry.status,'sent');assert.notEqual(answer,bad);
 assert.equal(h.asks.length,0);
});
test('V313 judge veto before sending and no ping-pong',async t=>{
 const h=setup(t,{judge:async()=> 'off_topic'});
 const {answer,entry}=await h.turn('哈1弓二怎么玩','群攻略 哈1 弓2 推荐酒特攻，补上爱普攻。');
 assert.doesNotMatch(answer,/酒特攻/);assert.match(answer,/喀戎/);
 assert.ok(entry.candidates.some(c=>!c.safe&&c.issues.includes('review_off_topic')));
});
test('V313 explicit ratings reach the anonymous ledger and never generate a reply',async t=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'hades-votes-'));
 t.after(()=>fs.rmSync(root,{force:true,recursive:true}));
 const ledger=createLedger(root,42,{schedule:false});
 let delivered;
 const h=setup(t,{ledger,pending:{onDelivery:f=>{delivered=f},resolved(){},close(){}}});
 await h.turn('战冲的数值');
 assert.doesNotMatch(h.sent[0],/大拇指/);assert.ok(withFeedbackFooter(h.sent[0]).endsWith(FEEDBACK_FOOTER));
 const vote=(user,text,id)=>h.rev.observe(h.event(text,user,id));
 assert.equal(vote(8,'👍',-1),null);
 assert.equal(vote(7,'👍',-1)?.explicit,true);
 assert.equal(vote(7,'👎',-1),null);
 await h.turn('【大拇指】');assert.equal(h.sent.length,1);
 const event=h.event('图片');
 h.rev.noteDelivery({event,replyIds:[-2],kind:'image'});
 vote(7,'【摇食指】',-2);
 delivered({event:h.event('补答'),replyIds:[-3],kind:'supplement'});
 vote(7,'【大拇指】',-3);
 const {day}=ledger.snapshot();
 assert.equal(day.thumbsUp,2);assert.equal(day.thumbsDown,1);assert.equal(day.total,3);
 ledger.close();
 const file=fs.readFileSync(path.join(ledger.folder,'state.json'),'utf8');
 assert.doesNotMatch(file,/user_id|message_id|replyIds|大拇指/);
});
test('V313 do not force specialist routes when context changes',()=>{
 for(const q of ['二代战冲伤害','剑二战冲怎么玩','剑四战冲怎么玩','一代手柄维修','一代黑1搭配','哈1战神传奇有哪些视频','哈1弓1和弓2谁更强','哈2杖3的前置祝福','群友黑1配装'])
  assert.equal(focusedAnswer(q),null,q);
});
test('V313 broaden previously missed terms',async t=>{
 for(const [q,re] of [['战冲的数值',/利刃冲刺/],['战神有哪些主槽',/致命诅咒.*利刃冲刺/],['二代战神蓄力法阵的数值',/绞肉机器/],['黑1的祝福，锤子，镜子',/冲天勾拳/],['酒神的欢庆迷雾能持续多久',/5 秒/],['战传的前置祝福是什么',/战患轮回/],['2代爱神祝福',/心动打击/]]){
  const h=setup(t);const {answer}=await h.turn(q);assert.match(answer,re,q+' '+answer);
 }
});
test('same character aliases can answer bond questions',()=>{
 const question='查资料尼克斯好感度';
 for(const name of ['倪克斯','尼克斯']){
  const result=evaluate({question,source:'guides',answer:'一代群攻略 · '+name+'好感度解锁：先推进与混沌的剧情。'});
  assert.ok(!result.issues.includes('focus_mismatch'));
 }
});
