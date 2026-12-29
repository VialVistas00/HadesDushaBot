import test from 'node:test';
import assert from 'node:assert/strict';
import {createReviewer} from './v3-review.js';
import {createEvidence} from './v3-evidence.js';

import {segment,learnedVideo} from './v32-video.js';
import {rerollAnswer,hammerSlots,hammerEligibility,hammerChanceAnswer,hammerPairFollowup,ammoPairAnswer,reloadAnswer,videoTopic} from './v310-coach.js';

function harness(t,videoLookup=()=>null){
 let n=0;
 const calls=[];
 const proof=createEvidence([1,2].map(g=>({game:'hades'+g,intent:'effect',names:['神圣冲刺'],
  answer:g===1?'冲刺时可以反弹并造成伤害。':'反弹窗口约为0.175秒。',sources:['local']})));
 const wrong='群攻略 · 哈1 盾3\n建议使用雷霆乱舞，把飞盾留在敌人身边输出。';
 const engine=createReviewer({group:42,proof,schedule:false,videoLookup,
  lookup:()=>{calls.push('guide');return wrong},ledger:{record(){},feedback(){},preference(){return null}},
  ask:async()=>{calls.push('service');return {related:true,answer:'【一代】使用雷霆乱舞和盾冲配合进行攻击。',evidence:{grounded:true}}}});
 t.after(()=>engine.close());
 return async (question,initial=wrong)=>{
  const event={group_id:42,user_id:++n+10,self_id:1,message_id:n,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let answer='';
  const entry=await engine.reply({question,event,initial,send:async s=>{answer=s;return {ok:true}}});
  assert.deepEqual(calls,[],question);
  assert.doesNotMatch(answer,/雷霆乱舞|群攻略/);
  return {answer,source:entry?.source};
 };
}
test('video-only misses cannot leak another build from preview, lookup or service',async t=>{
 const ask=harness(t);
 for(const [q,need] of [
  ['盾三慧特和猎特视频笔记',/一套打法/],
  ['盾三和剑二实战视频笔记',/一把武器/],
  ['宙斯盾和阿喀琉斯矛视频笔记',/一把武器/],
  ['哈1和哈2神圣冲刺视频笔记',/先选一代或二代/],
  ['盾三慧特怎么配，看看视频笔记',/没有查到对应的视频笔记/],
  ['B站盾三猎特最新打法',/没有查到/],
  ['哈二盾三慧特视频笔记',/游戏代数/]
 ]){
  const r=await ask(q);
  assert.equal(r.source,'fallback',q);
  assert.match(r.answer,need,q);
 }
 assert.equal((await ask('视频剪辑怎么学',null)).answer,'');
});
test('ordinary same-weapon comparisons use separate profiles',async t=>{
 const ask=harness(t);
 for(const q of ['盾三慧特和猎特哪个好','盾3猎特与盾3慧特怎么选']){
  const {answer}=await ask(q);
  assert.match(answer,/慧特.*反弹/);assert.match(answer,/猎特.*暴击/);
 }
});
test('a shared entity following both game names still produces both versions',async t=>{
 const ask=harness(t);
 for(const q of ['哈1和哈2神圣冲刺有什么区别','二代与一代的神圣冲刺效果一样吗','哈1神圣冲刺跟哈2神圣冲刺的效果有什么不同']){
  const {answer}=await ask(q);
  assert.match(answer,/【一代】.*可以反弹/);assert.match(answer,/【二代】.*0.175/);
 }
});

test('explicit video fallback routes before general coaching and retains the timestamp',async t=>{
 const topic=videoTopic('盾三海特没出海雷怎么办');
 const card={...topic,mid:95452931,weapon:'盾3',game:1,verified:true,page:2,start:75,
  source:'a'.repeat(64),tip:'没拿到海雷时，先用飞盾击退小怪，给自己留出走位空间。'};
 const ask=harness(t,q=>segment(q,1,[card]));
 for(const prefix of ['B站','视频里','UP主','Mysterra']){
  const q=prefix+'盾三海特没出海雷怎么办';
  const {answer}=await ask(q);
  assert.ok(answer.includes(card.tip),q+' '+answer);
  assert.ok(answer.includes(card.bv+' · P2 1:15'),q);
  const alias=await ask(prefix+'宙斯盾海特没出海雷怎么办');
  assert.equal(alias.answer,answer);
  const miss=await ask(prefix+'盾三慧特没出慧冲怎么办');
  assert.match(miss.answer,/没有查到对应的视频笔记/,prefix);
 }
 const normal=await ask('盾三慧特没出慧冲怎么办');
 assert.match(normal.answer,/缺慧冲/);
});
test('QQ progress reply retains only counts from the private status report',async t=>{
 const report={author:95452931,counts:{review:99,retry:5},reviewQueue:{due:2,reviewRetry:1,publishRetry:3},completedFull:17,last:'private',
  mechanics:{blocked:3,archived:4,questions:['private']},error:'private'};
 const ask=harness(t,q=>learnedVideo(q,0,undefined,f=>f==='status.json'?report:{}));
 for(const q of ['视频学习进度','B站学了多少','Mysterra学习进度']){
  const {answer}=await ask(q,null);
  assert.match(answer,/全片完成 17 条/);
  assert.match(answer,/待复核 2 条，复核重试 1 条，发布重试 3 条/);
  assert.match(answer,/学习重试 5 条/);
  assert.match(answer,/发布受阻 3 张，已归档待复核 4 张/);
  assert.doesNotMatch(answer,/private/);
 }
});
test('video follow-ups retain the build but distinguish a second source and isolate people',async t=>{
 const summary={...videoTopic('盾三海特'),mid:95452931,weapon:'盾3',game:1,verified:true,page:1,start:30,
  source:'a'.repeat(64),tip:'盾三海特先拿暴风乱舞，把敌人推向墙角。'};
 const backup={...summary,...videoTopic('盾三海特没出海雷怎么办'),page:2,start:75,
  tip:'没出海雷就继续靠墙打，先保证海特覆盖。'};
 const rows=[summary,backup];
 let mid=0,now=1000;
 const engine=createReviewer({group:42,schedule:false,clock:()=>now,videoLookup:q=>segment(q,0,rows),
  ledger:{record(){},feedback(){},preference(){return null}},lookup:()=>null,ask:async()=>({related:false})});
 t.after(()=>engine.close());
 async function turn(text,user=11,quote){
  const event={group_id:42,user_id:user,self_id:1,message_id:++mid,
    message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]};
  if(quote)event.message.unshift({type:'reply',data:{id:quote}});
  let answer='';
  await engine.reply({event,question:text,send:async s=>{answer=s;return {ok:true,replyIds:[mid+1000]}}});
  return answer;
 }
 const first='宙斯盾海特视频笔记',follow='那没出海雷呢';
 assert.match(await turn(first),/暴风乱舞/);
 assert.doesNotMatch(await turn(follow,12),/靠墙打/);
 const reply=await turn(follow);
 assert.ok(reply.includes(backup.tip),reply);
 assert.ok(reply.includes(backup.bv+' · P2 1:15'));
 assert.match(reply,/另一条视频/);
 assert.ok((await turn('出处呢')).includes(backup.bv));
 await turn(first,13);
 assert.doesNotMatch(await turn('那阿喀琉斯矛没出海雷呢',13),/靠墙打/);
 await turn(first,14);
 assert.doesNotMatch(await turn('那哈二没出海雷呢',14),/靠墙打/);
 await turn(first,15);
 now+=180001;
 assert.doesNotMatch(await turn(follow,15),/靠墙打/);
 await turn(first,18);
 const fact=await turn('原视频里没出海雷吗？',18);
 assert.match(fact,/无法确认/);
 assert.doesNotMatch(fact,/靠墙打|BV12w411F735/);
 assert.ok((await turn(follow,18)).includes(backup.bv));
 await turn(first,19);
 const firstId=mid+1000;
 await turn(follow,19);
 const secondId=mid+1000;
 const original=await turn('原视频的出处呢？',19);
 assert.ok(original.includes(summary.bv+' · P1 0:30'),original);
 assert.ok(!original.includes(backup.bv));
 assert.ok((await turn('刚才那条的出处呢',19)).includes(backup.bv+' · P2 1:15'));
 assert.ok((await turn('出处呢',19,firstId)).includes(summary.bv));
 assert.ok((await turn('出处呢',19,secondId)).includes(backup.bv));
 assert.ok(!(await turn('原视频的出处呢',20,secondId)).includes(summary.bv));
 const unknown=await turn('原视频里没出海雷吗？',19);
 assert.match(unknown,/无法确认/);
 assert.ok(unknown.includes(summary.bv),unknown);
 assert.ok(!unknown.includes(backup.bv));
 assert.ok((await turn('出处呢',19)).includes(summary.bv));
 const latest=await turn('刚才那条里没出海雷吗？',19);
 assert.ok(latest.includes(backup.bv),latest);
 assert.match(latest,/无法确认/);
 await turn(first,22);
 for(const q of ['他这局出没出海雷','最后出了没','海雷最后拿到了吗','视频里有没有拿']){
  const result=await turn(q,22);
  assert.match(result,/无法确认/,q);
  assert.ok(result.includes(summary.bv),q);
  assert.doesNotMatch(result,/靠墙打/);
 }
 await turn(first,23);
 assert.match(await turn('最后出了没',23),/哪一项|哪个祝福/);
 assert.ok(!(await turn('最后出了没',24)).includes(summary.bv));
 await turn(first,25);
 await turn(follow,25);
 assert.ok((await turn('原视频最后出了没',25)).includes(summary.bv));
 assert.ok((await turn('视频里有没有拿',25)).includes(summary.bv));
 assert.ok((await turn('刚才那条最后出了没',25)).includes(backup.bv));
 await turn(first,27);
 await turn(follow,27);
 const beforeTimeout=await turn('最后出了没',27);
 assert.ok(beforeTimeout.includes(backup.bv));
 assert.doesNotMatch(beforeTimeout,/靠墙打/);
 await turn(first,21);
 now+=120000;
 await turn(follow,21);
 now+=60001;
 assert.ok(!(await turn('最后出了没',27)).includes(backup.bv));
 const expired=await turn('原视频的出处呢',21);
 assert.match(expired,/过期/);
 assert.doesNotMatch(expired,/BV/);
 assert.ok((await turn('刚才那条的出处呢',21)).includes(backup.bv));
 await turn(first,16);
 rows.pop();
 assert.match(await turn(follow,16),/没有查到对应的视频笔记/);
 const wisdom={...summary,...videoTopic('盾三慧特'),tip:'盾三慧特先拿神圣乱舞，用飞盾持续反弹飞弹。'};
 rows.push(wisdom,{...wisdom,kind:'coach-alternative',tip:'缺慧冲先架盾挡正面飞弹。缺慧大就等安全窗口再输出。'});
 await turn('宙斯盾慧特视频笔记',17);
 const same=await turn('那没拿到神圣冲刺怎么办？',17);
 assert.match(same,/架盾挡正面飞弹/);
 assert.doesNotMatch(same,/另一条视频/);
 await turn('宙斯盾慧特慧冲和慧大都没拿到视频笔记',28);
 assert.match(await turn('最后出了没',28),/哪个祝福/);
 const war={...summary,...videoTopic('盾三战特'),tip:'盾三战特：这局用痛苦诅咒配不可终日，没出灭顶之灾，前期靠混沌乱舞补直伤。'};
 rows.push(war);
 await turn('盾三战特视频笔记',26);
 for(const q of ['他这局拿没拿灭顶之灾','最后出了没','视频里有没有拿']){
  const actual=await turn(q,26);
  assert.match(actual,/没出灭顶之灾/,q);
  assert.match(actual,/当局记录/,q);
 }
 assert.ok(same.includes(wisdom.bv));
});
test('bare pickup replies require a delivered clarification in the same active conversation',async t=>{
 const row={...videoTopic('盾三慧特'),mid:95452931,weapon:'盾3',game:1,verified:true,page:1,start:65,
  source:'a'.repeat(64),tip:'盾三慧特：这局第三层才补慧冲和慧大，没拿混沌乱舞。'};
 let now=100,mid=0;
 const proof=createEvidence([{game:'hades1',intent:'effect',names:['神圣冲刺'],
  answer:'冲刺时可以反弹并造成伤害。',sources:['local']}]);
 const engine=createReviewer({group:42,proof,schedule:false,clock:()=>now,videoLookup:q=>segment(q,1,[row]),
  ledger:{record(){},feedback(){},preference(){return null}},lookup:()=>null,ask:async()=>({related:false})});
 t.after(()=>engine.close());
 async function turn(user,text,ok=true,quote){
  const event={group_id:42,user_id:user,self_id:1,message_id:++mid,
    message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]};
  if(quote)event.message.unshift({type:'reply',data:{id:quote}});
  let answer='';
  await engine.reply({event,question:text,send:async s=>{answer=s;return {ok,replyIds:[mid+500]}}});
  return answer;
 }
 const first='宙斯盾慧特视频笔记',ask='最后出了没';
 await turn(21,first);
 assert.match(await turn(21,ask),/哪个祝福/);
 const promptId=mid+500;
 assert.doesNotMatch(await turn(22,'慧冲',true,promptId),/当局记录/);
 const result=await turn(21,'慧冲');
 assert.match(result,/当局记录/);
 assert.ok(result.includes(row.bv));
 assert.doesNotMatch(await turn(21,'慧大'),/当局记录/);
 await turn(23,first);
 await turn(23,ask,false);
 assert.doesNotMatch(await turn(23,'慧冲'),/当局记录/);
 await turn(24,first);
 await turn(24,ask);
 assert.match(await turn(24,'神圣冲刺',true,mid+500),/当局记录/);
 await turn(26,first);
 await turn(26,ask);
 const mechanic=await turn(26,'哈一神圣冲刺有什么效果');
 assert.match(mechanic,/反弹/);
 assert.doesNotMatch(mechanic,/当局记录/);
 await turn(27,first);
 await turn(27,ask);
 assert.match(await turn(27,'我问的是慧冲'),/当局记录/);
 await turn(28,first);
 await turn(28,ask);
 const missing=await turn(28,'海雷');
 assert.match(missing,/无法确认/);
 assert.ok(missing.includes(row.bv));
 for(const [user,reply] of [[29,'慧冲和慧大'],[30,'神圣冲刺、雅典娜之援']]){
  await turn(user,first);
  await turn(user,ask);
  const both=await turn(user,reply);
  assert.match(both,/当局记录/);
  assert.equal(both.match(/第三层才补慧冲和慧大/g)?.length,1);
  assert.equal(both.split(row.bv).length,2);
 }
 await turn(31,first);
 await turn(31,ask);
 const partial=await turn(31,'慧冲和海雷');
 assert.match(partial,/第三层才补慧冲/);
 assert.match(partial,/海雷.*无法确认/);
 assert.doesNotMatch(partial,/慧大|混沌乱舞/);
 await turn(34,first);
 await turn(34,ask);
 assert.match(await turn(34,'慧冲、慧大和混沌乱舞'),/第三层才补慧冲和慧大，没拿混沌乱舞/);
 await turn(32,first);
 await turn(32,ask);
 assert.match(await turn(32,'两个都问'),/名称|哪两项/);
 assert.match(await turn(32,'慧大和慧冲'),/当局记录/);
 await turn(33,'宙斯盾慧特慧冲和慧大视频笔记');
 assert.match(await turn(33,ask),/哪个祝福/);
 assert.match(await turn(33,'两个都问'),/第三层才补慧冲和慧大/);
 await turn(35,first);
 assert.match(await turn(35,'这局拿到慧冲了吗'),/当局记录/);
 assert.match(await turn(35,'那第几层拿的？'),/第三层才补慧冲/);
 await turn(36,first);
 assert.match(await turn(36,'什么时候拿的'),/哪个祝福/);
 assert.match(await turn(36,'混沌乱舞'),/没拿混沌乱舞/);
 await turn(37,first);
 const anchor=await turn(37,'对应片段从哪开始？');
 assert.match(anchor,/片段起点.*P1 1:05/);
 assert.doesNotMatch(anchor,/第三层/);
 const stamp=await turn(37,'视频里几分几秒拿到慧冲？');
 assert.match(stamp,/具体时间未记录/);
 assert.match(stamp,/第三层才补慧冲/);
 assert.match(await turn(37,'那是第几分钟拿的？'),/具体时间未记录/);
 await turn(38,first);
 assert.match(await turn(38,'几分几秒拿的？'),/哪个祝福/);
 assert.match(await turn(38,'慧冲'),/具体时间未记录/);
 await turn(25,first);
 await turn(25,ask);
 now+=180001;
 assert.doesNotMatch(await turn(25,'慧冲'),/当局记录/);
});
test('cannon three clarifies automatic reload before teaching the manual shot',async t=>{
 const ask=harness(t);
 for(const q of ['炮三自动换弹怎么练','赫斯提亚炮自动装填能触发强化射击吗']){
  const result=await ask(q,null);
  assert.match(result.answer,/自动.*不能|不能.*自动/,q);
  assert.match(result.answer,/手动装填.*下一发/,q);
  assert.doesNotMatch(result.answer,/Mysterra/);
 }
 assert.match((await ask('炮三自动换弹视频教学',null)).answer,/没有查到对应的视频笔记/);
});
test('manual reload follow-ups preserve the Hestia exception and stop at weapon or user switches',async t=>{
 let id=0,now=1000;
 const engine=createReviewer({group:42,clock:()=>now,schedule:false,videoLookup:()=>null,
  ledger:{record(){},feedback(){},preference(){return null}},lookup:()=>null,ask:async()=>({related:false})});
 t.after(()=>engine.close());
 async function turn(text,user=11){
  const event={group_id:42,user_id:user,self_id:1,message_id:++id,
    message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]};
  let answer='';
  await engine.reply({question:text,event,send:async s=>{answer=s;return {ok:true}}});
  return answer;
 }
 assert.match(await turn('炮三狙击怎么练'),/手动换弹/);
 assert.match(await turn('那自动换弹呢？'),/自动换弹不能触发强化射击/);
 assert.doesNotMatch(await turn('必须打空吗',12),/满弹匣|赫斯提亚/);
 assert.match(await turn('必须打空吗'),/不用打空/);
 assert.match(await turn('满弹匣能手动装填吗'),/满弹匣.*可以/);
 assert.match(await turn('正在装填时能再按一次吗'),/装填中.*不会/);
 assert.match(await turn('出处呢'),/Combat\.lua.*ManualReload/);
 assert.doesNotMatch(await turn('那炮二满弹匣能手动装填吗'),/满弹匣.*可以|赫斯提亚/);
 assert.match(await turn('那自动换弹呢'),/厄里斯[\s\S]*没有炮三的强化射击/);
 assert.match(await turn('那炮四呢'),/路西法[\s\S]*自动换弹/);
 assert.match(await turn('那炮三呢'),/自动换弹不能触发/);
 assert.match(await turn('那其他炮呢'),/炮一、炮二、炮四.*自动换弹/);
 assert.match(await turn('赫斯提亚炮满弹夹能换弹吗',13),/满弹匣.*可以/);
 assert.doesNotMatch(await turn('哈二炮三自动装填呢',14),/赫斯提亚/);
 now+=180001;
 assert.doesNotMatch(await turn('那必须打空吗',13),/不用打空/);
});

test('reload eligibility does not replace timing, damage, movement or source requests',()=>{
 for(const q of ['炮三打空弹匣要多久','炮三满弹匣伤害是多少','炮三打空弹匣之前怎么走位',
                 '炮三自动换弹视频教学','炮三与炮二满弹匣能装填吗','炮三自动换弹速度是多少']){
  assert.equal(reloadAnswer(q),null,q);
 }
 for(const q of ['炮三没打空能不能换弹','炮三满弹匣怎么换弹','炮3必须打空吗']){
  assert.match(reloadAnswer(q)?.answer,/不用打空/,q);
 }
});
test('ammo hammer exceptions do not leak into other games, negative or numeric requests',()=>{
 for(const q of ['炮三三发点射还要手动装填吗','狙击炮拿三发点射能自动换弹吗']){
  const result=reloadAnswer(q);
  assert.equal(result.reloadHammer,'三发点射');
  assert.match(result.answer,/不会自动触发强化射击.*手动装填/);
 }
 assert.match(reloadAnswer('炮四无尽弹夹需要换弹吗').answer,/弹药无限/);
 assert.match(reloadAnswer('炮二能拿无尽弹匣吗').answer,/炮四专属/);
 assert.match(reloadAnswer('炮一能拿高效上膛吗').answer,/锤子池没有/);
 const normal=reloadAnswer('炮四没拿到无尽弹匣满弹能换弹吗');
 assert.equal(normal.reloadHammer,null);
 assert.match(normal.answer,/满弹匣时不能/);
 for(const q of ['哈二炮三三发点射要换弹吗','炮四无尽弹匣伤害是多少','炮三三发点射换弹视频教学',
                 '炮三三发点射和无尽弹匣能同时拿吗','炮四无尽弹匣和炮三自动换弹哪个好']){
  assert.equal(reloadAnswer(q),null,q);
 }
});

test('hammer combinations use explicit exclusions and do not claim guaranteed drops',()=>{
 for(const [a,b,rule] of [
  ['无尽弹夹','破坏死光',/明确互斥/],
  ['无尽弹匣','三重死光',/没有直接互斥/],
  ['无尽弹匣','爆裂闪焰',/没有直接互斥/],
  ['三发点射','散弹发射',/霰弹发射明确互斥/],
  ['三发点射','连珠子弹',/明确互斥/],
  ['三发点射','集火射击',/未列入本机原版锤子池/],
  ['三发点射','无尽弹匣',/不能同时拿/]
 ]){
  for(const pair of [a+'和'+b,b+'跟'+a]){
   const q=pair+'能一起拿吗';
   const result=ammoPairAnswer(q);
   assert.match(result?.answer,rule,q);
   assert.ok(result.answer.includes('\n'));
   assert.equal(reloadAnswer(q),null);
  }
 }
 for(const q of ['二代三发点射跟霰弹发射互斥吗','无尽弹匣和三重死光一起出概率多少',
    '三发点射最后一发能出暴击吗','三发点射和霰弹发射视频里能一起拿吗',
    '三发点射和霰弹发射与连珠子弹能一起拿吗'])assert.equal(ammoPairAnswer(q),null,q);
});
test('hammer follow-ups use the referenced pair only for its owner and expire',async t=>{
 let id=0,now=1000;
 const engine=createReviewer({group:42,clock:()=>now,schedule:false,videoLookup:()=>null,
  ledger:{record(){},feedback(){},preference(){return null}},lookup:()=>null,ask:async()=>({related:false})});
 t.after(()=>engine.close());
 async function turn(text,user=11,quote=null,ok=true){
  const event={group_id:42,user_id:user,self_id:1,message_id:++id,
    message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]};
  if(quote)event.message.unshift({type:'reply',data:{id:quote}});
  let answer='';
  await engine.reply({question:text,event,send:async s=>{answer=s;return {ok,replyIds:[id+500]}}});
  return answer;
 }
 const first='炮四无尽弹夹和破坏死光能一起拿吗';
 assert.match(await turn(first),/明确互斥/);
 const source=id+500;
 assert.doesNotMatch(await turn('那概率多少',12,source),/破坏死光|无尽弹匣/);
 assert.doesNotMatch(await turn('那三重死光呢',12,source),/无尽弹匣/);
 assert.match(await turn('三发点射跟散弹发射互斥吗'),/三发点射和霰弹发射/);
 assert.match(await turn('换成连珠子弹呢'),/三发点射和连珠子弹/);
 assert.match(await turn('那三重死光呢',11,source),/无尽弹匣和三重死光/);
 await turn(first,17);
 assert.match(await turn('把地狱怒焰换成三重死光呢',17),/不在刚才的组合/);
 assert.match(await turn('把破坏死光换成无尽弹夹呢',17),/已经有无尽弹匣/);
 assert.match(await turn('那换成爆裂闪焰呢',17),/无尽弹匣和爆裂闪焰没有直接互斥/);
 await turn('炮四破坏死光和无尽弹夹冲突吗',18);
 const clarification=await turn('把其中一把换成三重死光呢',18);
 assert.match(clarification,/第一把破坏死光.*第二把无尽弹匣/);
 assert.doesNotMatch(await turn('前者',19),/三重死光/);
 assert.match(await turn('前者',18),/第一把从破坏死光换成三重死光/);
 assert.match(await turn('把后者换成地狱怒焰',18),/第二把从无尽弹匣换成地狱怒焰/);
 await turn(first,14,null,false);
 assert.doesNotMatch(await turn('那三重死光呢',14),/无尽弹匣/);
 await turn(first,15);
 assert.doesNotMatch(await turn('那哈二三重死光呢',15),/无尽弹匣/);
 await turn(first,16);
 now+=180001;
 assert.doesNotMatch(await turn('那三重死光呢',16),/无尽弹匣/);
});

test('changing the anchor or asking about stats does not silently replace the second hammer',()=>{
 const prev=ammoPairAnswer('炮四破坏死光跟无尽弹匣能一起拿吗');
 for(const q of ['把地狱怒焰换成三重死光呢','换成三重死光伤害呢','三重死光能出概率多少',
                 '三重死光的视频呢','改成无尽弹匣呢','那炮二和三重死光呢','二代呢']){
  assert.equal(hammerPairFollowup(q,prev),null,q);
 }
 assert.equal(hammerPairFollowup('换成三重死光呢',prev),'炮4无尽弹匣和三重死光能一起拿吗');
});

test('all ten Lucifer pairs agree in either order and reject other aspects',()=>{
 const hammers=['无尽弹匣','破坏死光','三重死光','爆裂闪焰','地狱怒焰'];
 for(const a of hammers)for(const b of hammers){
  if(a===b)continue;
  const q=a+'和'+b+'能一起拿吗';
  const hit=ammoPairAnswer('炮四'+q);
  assert.ok(hit?.answer.includes(a)&&hit.answer.includes(b),q);
  const blocked=[a,b].includes('无尽弹匣')&&[a,b].includes('破坏死光');
  assert.match(hit.answer,blocked?/明确互斥/:/没有直接互斥/);
  assert.match(ammoPairAnswer('炮三'+q).answer,/炮三不能拿/);
 }
});
test('explicit hammer replacement retains the untouched item',()=>{
 const prev=ammoPairAnswer('炮四破坏死光和无尽弹匣互斥吗');
 for(const [q,expected] of [
  ['把无尽弹夹换成三重死光呢','破坏死光和三重死光'],
  ['那把破坏死光改成地狱怒焰呢','无尽弹匣和地狱怒焰'],
  ['无尽弹匣换成爆裂闪焰','破坏死光和爆裂闪焰']
 ]){
  const follow=hammerPairFollowup(q,prev);
  assert.ok(follow?.includes(expected),q);
  assert.match(ammoPairAnswer(follow).answer,/没有直接互斥/);
 }
});
test('ordinal hammer replacements follow mention order, independent of the default anchor',()=>{
 for(const [names,first,last] of [
  ['破坏死光和无尽弹匣','破坏死光','无尽弹匣'],
  ['无尽弹夹和破坏死光','无尽弹匣','破坏死光']
 ]){
  const prev=ammoPairAnswer('炮四'+names+'冲突吗');
  for(const ordinal of ['第一把','刚才的第一把锤子','前者','第1个']){
   const result=hammerPairFollowup('把'+ordinal+'换成三重死光呢',prev);
   assert.ok(result?.includes(last)&&!result.includes(first),ordinal);
  }
  for(const ordinal of ['后者','第二把','第2个锤子']){
   const result=hammerPairFollowup(ordinal+'改成爆裂闪焰',prev);
   assert.ok(result?.includes(first)&&!result.includes(last),ordinal);
  }
 }
});

test('hammer eligibility never manufactures a percentage or converts a different probability question',()=>{
 const prev=ammoPairAnswer('三重死光和无尽弹匣冲突吗');
 for(const q of ['所以一定刷得到吗','那概率多少','那掉率呢','这两个一起出的概率是多少','能不能刷到？']){
  const hit=hammerChanceAnswer(q,prev);
  assert.match(hit?.answer,/不能保证.*无法算出具体掉落概率/,q);
  assert.doesNotMatch(hit.answer,/[%％]|百分之/);
  assert.deepEqual(hit.hammerPair.order,prev.hammerPair.order);
 }
 for(const q of ['群友统计无尽弹匣和三重死光的概率','三重死光和无尽弹匣暴击率多少',
                 '那触发概率呢','哈二无尽弹匣和三重死光掉率多少','截图里这两把的概率呢',
                 'B站三重死光和无尽弹匣能刷到吗','其他武器掉率呢']){
  assert.equal(hammerChanceAnswer(q,prev),null,q);
 }
 assert.equal(hammerChanceAnswer('那概率多少'),null);
 const absent=hammerChanceAnswer('那概率多少',ammoPairAnswer('三发点射和集火射击能一起拿吗'));
 assert.match(absent.answer,/未列入本机原版锤子池/);
 assert.equal(absent.compatibility,'unlisted');
 const other=hammerChanceAnswer('那概率多少',ammoPairAnswer('炮二无尽弹匣和三重死光能一起拿吗'));
 assert.match(other.answer,/炮二不能拿/);
});

test('hammer eligibility distinguishes unavailable, incompatible and eligible without inventing odds',()=>{
 const pair=ammoPairAnswer('无尽弹夹和三重死光能一起拿吗');
 for(const text of ['为什么刷不到','还要满足什么条件','需要哪些前提','所以一直刷不到是为什么']){
  const hit=hammerEligibility(text,pair);
  assert.match(hit?.answer,/炮四.*破坏死光.*随机/,text);
  assert.doesNotMatch(hit.answer,/%|百分之/);
 }
 for(const text of ['那双重祝福为什么刷不到','哈二为什么不出','盾三前置是什么','宙斯祝福出现率多少',
                    '无尽弹匣和三重死光群友统计','无尽弹匣视频里为什么没有','那霰弹发射呢']){
  assert.equal(hammerEligibility(text,pair),null,text);
 }
 assert.equal(hammerEligibility('为什么刷不到'),null);
 assert.doesNotMatch(hammerEligibility('炮三无尽弹匣为什么刷不到').answer,/随机/);
 assert.match(hammerEligibility('三发点射和连珠子弹为什么刷不到').answer,/明确互斥/);
 assert.match(hammerEligibility('高效上膛为什么刷不到').answer,/未列入/);
});

test('approval process distinguishes blocked slots from absent upgrades',()=>{
 const initial=hammerSlots('一代锤子为什么只有两个能选');
 assert.match(initial.answer,/生成3项.*1级可选2项.*2级可选1项/);
 assert.match(initial.answer,/无法断定/);
 assert.match(hammerSlots('那两级呢',initial).answer,/2级可选1项/);
 assert.match(hammerSlots('是随机的吗',initial).answer,/随机禁用/);
 assert.match(hammerSlots('无尽弹匣刷不到是审批流程吗').answer,/形态、前置和互斥/);
 for(const q of ['那两级呢','二代锤子为什么只有两个能选','锤子一局能拿几把','审批流程几热',
                 '炮三和三发点射为什么刷不到','视频中锤子为什么只有两个能选','二代审批流程会影响祝福吗']){
  assert.equal(hammerSlots(q),null,q);
 }
});

test('approval follows the selected menu without confusing stock, level gains or unrelated questions',()=>{
 const boon=hammerSlots('审批流程会影响祝福吗');
 assert.match(boon.answer,/祝福.*可选2项/);
 const pom=hammerSlots('那力量石榴呢',boon);
 assert.match(pom.answer,/不会扣掉.*等级/);
 assert.match(hammerSlots('是随机的吗',pom).answer,/石榴.*随机禁用/);
 const chaos=hammerSlots('那卡俄斯呢',pom);
 assert.match(hammerSlots('满级呢',chaos).answer,/混沌.*2级可选1项/);
 const shop=hammerSlots('卡戎商店会少卖东西吗',chaos);
 assert.match(shop.answer,/不会.*货架/);
 assert.match(hammerSlots('审批流程让商店少卖祝福吗').answer,/不会.*货架/);
 assert.match(hammerSlots('审批流程影响商店买到的祝福吗').answer,/祝福.*可选/);
 for(const q of ['审批流程会降低祝福稀有度吗','审批流程影响商店价格吗','审批流程会影响混沌乱舞吗','哈二石榴审批流程是什么','那石榴呢','卡戎商店会少卖东西吗']){
  assert.equal(hammerSlots(q),null,q);
 }
});

test('menu rerolls distinguish hammers, locked slots and per-reward costs',()=>{
 const hammer=rerollAnswer('一代锤子能用绿骰重投吗');
 assert.match(hammer.answer,/锤子.*不能.*重掷/);
 assert.doesNotMatch(rerollAnswer('第二次多少',hammer).answer,/花2颗/);
 for(const topic of ['祝福','混沌','石榴']){
  const roll=rerollAnswer('那'+topic+'呢',hammer);
  assert.match(roll.answer,/首次花1颗.*第2次花2颗.*第3次花3颗.*重新从1颗/);
  const locked=rerollAnswer('审批流程锁住的栏位会变吗',roll);
  assert.match(locked.answer,/重新随机.*可能仍是原位置.*上限不变/);
  assert.match(rerollAnswer('那锤子呢',locked).answer,/不能.*重掷/);
 }
 assert.match(rerollAnswer('紫骰能重掷石榴吗').answer,/逆天改命.*房间奖励.*铜唇铁舌/);
 for(const q of ['第二次多少','那祝福呢','哈二锤子能重掷吗','重掷祝福视频','绿骰祝福出现概率','哈二商店能重掷吗','混沌乱舞能重掷吗']){
  assert.equal(rerollAnswer(q),null,q);
 }
});

test('shop stock, acquired boons, well inventory and purging options have distinct reroll rules',()=>{
 const well=rerollAnswer('卡戎之井能用绿骰重掷吗');
 assert.match(well.answer,/商品.*首次花1颗.*第2次花2颗/);
 const shared=rerollAnswer('和祝福共用骰子吗',well);
 assert.equal(shared.rerollMenu,'卡戎之井');
 assert.match(shared.answer,/共用.*余额.*加价分开/);
 assert.match(rerollAnswer('同房间会一起涨价吗',shared).answer,/井和净化池分别/);
 assert.match(rerollAnswer('第二次多少',shared).answer,/卡戎之井.*2颗/);
 const pool=rerollAnswer('那净化池呢',well);
 assert.match(rerollAnswer('为什么不能重掷',pool).answer,/剩余.*可出售.*不能重掷/);
 assert.match(rerollAnswer('商店能重掷吗').answer,/货架不能.*卡戎之井可以/);
 assert.match(rerollAnswer('商店买的石榴可以重掷吗').answer,/石榴升级菜单/);
 assert.match(rerollAnswer('卡戎之井和净化池共用骰子吗').answer,/共用.*分开/);
 for(const q of ['那净化池呢','和祝福共用骰子吗','同房间会一起涨价吗','二代卡戎之井能重掷吗',
                 '卡戎之井商品价格多少','卡戎商店商品和祝福价格一起涨价吗']){
  assert.equal(rerollAnswer(q),null,q);
 }
});
test('reroll exclusions use remaining shop inventory and currently owned boons',()=>{
 const well=rerollAnswer('卡戎之井能重掷吗');
 const pool=rerollAnswer('净化池能重掷吗');
 const boon=rerollAnswer('祝福能重掷吗');
 assert.match(rerollAnswer('买过的还会回来吗',well).answer,/剩余商品中随机排除一项/);
 assert.match(rerollAnswer('卖掉的祝福还会出现吗',pool).answer,/不再由你持有/);
 assert.match(rerollAnswer('没卖的会重复吗',pool).answer,/没卖的祝福可能重复/);
 assert.match(rerollAnswer('那锁住的也会变吗',pool).answer,/不使用审批流程/);
 assert.match(rerollAnswer('那锁住的也会变吗',boon).answer,/重新随机/);
 assert.match(rerollAnswer('石榴重掷会重复吗').answer,/随机排除一项/);
 assert.match(rerollAnswer('混沌重掷会重复吗').answer,/临时惩罚.*永久祝福/);
 assert.equal(rerollAnswer('卖掉的还能回来吗',well),null);
 assert.equal(rerollAnswer('买过的还能回来吗',pool),null);
 assert.equal(rerollAnswer('原来的选项会重复吗'),null);
 assert.equal(rerollAnswer('二代卡戎之井重掷会重复吗'),null);
});
test('missing archived prerequisites reject a wrong preview, other guides and modern service',async t=>{
 let requests=0;
 const wrong='群攻略 · 哈2 · 早期体验版（旧版本，仅供参考）\n灭世风暴 祝福前置\n旧版图鉴中灭世风暴需要两组祝福中任选一项。';
 const engine=createReviewer({group:42,schedule:false,lookup:()=>wrong,
  ledger:{record(){},feedback(){},preference(){return null}},
  ask:async()=>{requests++;return {related:true,answer:'当前版本的前置条件'}}});
 t.after(()=>engine.close());
 let id=0;
 for(const question of ['查群文件 哈二旧版炽烈光环的前置','哈二旧版碎冰重击前置是什么？']){
  const event={group_id:42,user_id:11,self_id:1,message_id:++id,
   message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let answer='';
  await engine.reply({question,event,initial:wrong,send:async s=>{answer=s;return {ok:true}}});
  assert.match(answer,/旧版.*没有找到/);
  assert.doesNotMatch(answer,/灭世风暴|当前版本/);
 }
 assert.equal(requests,0);
});
