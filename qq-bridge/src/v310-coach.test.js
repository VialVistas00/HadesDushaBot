import test from 'node:test';
import assert from 'node:assert/strict';
import {coachAnswer} from './v310-coach.js';
import {createReviewer} from './v3-review.js';
import fs from 'node:fs';
const profiles=JSON.parse(fs.readFileSync(new URL('./v310-profiles.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
test('all 44 reviewed topics can be selected by their own name',()=>{
 for(const p of profiles)assert.equal(coachAnswer(p.topic+'怎么玩')?.topic,p.topic,p.topic);
});
test('avoid hijacking broad, incompatible, factual and unrelated questions',()=>{
 for(const s of ['拳三怎么玩','盾三怎么玩','盾三冰特和慧特哪个好','哈二盾三慧特怎么玩','一代湿婆怎么打','盾三慧特51热怎么打','群友盾三慧特怎么玩','盾三慧特解锁条件','盾三慧特截图怎么配','我没有显卡怎么办','盾三慧特伤害多少','哈2战衣四前置','盾三猎特和剑一雷普怎么配'])assert.equal(coachAnswer(s),null,s);
 assert.equal(coachAnswer('没有显卡怎么办','盾三慧特'),null);
});
test('special and timing questions',()=>{
 for(const [q,expected] of [['宙斯盾神圣乱舞怎么玩','飞盾'],['盾3慧特先拿什么','第三层'],['盾三慧特打冥王怎么打','投矛'],['盾四酒投没有额外血石怎么办','分批'],['盾三战特没拿到灭顶之灾怎么办','混沌乱舞'],['哈2战衣四怎么接特技','第三段']]){
  assert.ok(coachAnswer(q)?.answer.includes(expected),q);
 }
});
function conversation(t){
 let now=1000000,n=0;
 const engine=createReviewer({group:42,clock:()=>now,lookup:()=>null,schedule:false,ledger:{record(){},preference(){return null},feedback(){}},ask:async()=>({related:false})});
 async function query(question,user_id=2,reply){
  const event={group_id:42,message_id:++n,user_id,self_id:1,message_type:'group',message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  if(reply)event.message.unshift({type:'reply',data:{id:reply}});
  let a='';
  await engine.reply({event,question,send:async text=>{a=text;return {ok:true,replyIds:[100+n]}}});
  return a;
 }
 t.after(()=>engine.close());
 return {query,expire:()=>{now+=181000}};
}
test('multi-turn missing-slot and boss follow-ups stay private to the asker',async t=>{
 const {query,expire}=conversation(t);
 assert.match(await query('盾三慧特怎么玩'),/飞盾/);
 assert.doesNotMatch(await query('没拿到慧冲怎么办',3),/飞盾|第三层/);
 assert.match(await query('没拿到慧冲怎么办'),/正面飞弹/);
 assert.match(await query('那打冥王呢'),/投矛/);
 assert.match(await query('出处呢'),/Mysterra/);
 expire();
 assert.doesNotMatch(await query('没拿到慧冲怎么办'),/飞盾|第三层/);
});
test('short follow-ups distinguish the core boon, support slots and unrelated upgrades',()=>{
 const ask=q=>coachAnswer(q,'盾三慧特')?.answer;
 assert.match(ask('没拿到慧特怎么办'),/改冰特/);
 assert.match(ask('那慧冲呢'),/神圣冲刺/);
 assert.match(ask('那慧大呢'),/雅典娜之援/);
 assert.equal(ask('没拿到双刃怎么办'),undefined);
 assert.equal(ask('没出烈酒怎么办'),undefined);
 assert.equal(coachAnswer('那慧冲呢'),null);
});
test('distinguish a missing core from a missing support in both word orders',()=>{
 const ask=(p,q)=>coachAnswer(q,p)?.answer;
 for(const q of ['暴雨突刺没出怎么办','没出暴雨突刺怎么办','那拿不到暴雨呢'])
  assert.match(ask('矛二暴雨',q),/普通突刺/);
 for(const q of ['没拿到酒投怎么办','致幻爆破没出怎么办'])assert.match(ask('盾四酒投',q),/换海投/);
 for(const q of ['没抓取怎么办','没额外血石怎么办'])assert.match(ask('盾四酒投',q),/分批/);
 assert.match(ask('盾三战特','没拿到战特怎么办'),/痛苦诅咒/);
 assert.match(ask('盾三战特','没有不可终日怎么办'),/缺不可终日/);
 assert.match(ask('盾三战特','没混沌乱舞怎么办'),/少依赖特攻直伤/);
 assert.equal(ask('盾三战特','盾三战特没出双刃怎么办'),undefined);
 assert.match(ask('矛二暴雨','换成盾三战特怎么玩'),/痛苦诅咒/);
});
test('a drawback question is not a missing component or a boss-specific question',()=>{
 for(const q of ['盾三慧特有什么缺点','那有什么风险','这套有哪些短板']){
  const h=coachAnswer(q,'盾三慧特');
  assert.equal(h?.topic,'盾三慧特');
  assert.match(h.answer,/近战/);assert.doesNotMatch(h.answer,/替代建议|投矛/);
 }
});

test('reviewer keeps the selected slot across turns and drops it on a weapon switch',async t=>{
 const {query}=conversation(t);
 assert.match(await query('剑二慧普怎么玩'),/双刃击剑/);
 assert.match(await query('慧普没拿到怎么办'),/侧面冲刺攻击/);
 assert.match(await query('双刃击剑没出怎么办'),/单次冲刺攻击/);
 assert.match(await query('换成盾三酒特怎么玩'),/醉酒乱舞/);
 assert.match(await query('酒特没拿到怎么办'),/换冰特/);
 assert.match(await query('缺烈酒入喉怎么办'),/剩余泉水/);
 assert.doesNotMatch(await query('没拿到双刃击剑怎么办'),/单次冲刺攻击|醉酒乱舞|剩余泉水/);
});
test('full and abbreviated core boon names follow the same route',()=>{
 for(const [topic,terms,match] of [['剑二慧普',['慧普','神圣攻击'],/侧面冲刺攻击/],['盾三酒特',['酒特','醉酒乱舞'],/换冰特/]]){
  for(const term of terms)for(const q of [term+'没出怎么办','拿不到'+term+'怎么办','那没拿到'+term+'呢']){
   assert.match(coachAnswer(q,topic)?.answer,match,q);
  }
 }
});
test('inventory statements and general questions do not invent missing boons',()=>{
 for(const q of ['盾三慧特不缺慧冲怎么打','盾三慧特并不缺少慧大怎么打','盾三慧特有没有操作技巧','盾三慧特没有什么缺点吗','盾三慧特不是没拿到慧冲怎么打']){
  const a=coachAnswer(q)?.answer;
  assert.ok(a,q);assert.doesNotMatch(a,/替代建议/,q);
 }
});
test('explicitly missing slots win over already owned items, including reversed order',()=>{
 const cases=[
  ['有慧冲但缺慧大怎么办',/没慧大/],
  ['有慧大没慧冲怎么办',/缺慧冲/],
  ['不缺慧大，缺慧冲',/缺慧冲/],
  ['没出慧特但有慧大怎么办',/改冰特/],
  ['已有神圣冲刺，没出神圣乱舞怎么办',/改冰特/],
  ['盾三慧特没有雅典娜之援但已有神圣冲刺',/没慧大/],
  ['慧冲没出慧大有了怎么办',/缺慧冲/],
  ['慧冲和慧大都没出怎么办',/两项都缺/],
  ['没拿到慧大和慧冲怎么办',/两项都缺/]
 ];
 for(const [q,re] of cases)assert.match(coachAnswer(q,'盾三慧特')?.answer,re,q);
});
test('reviewer follows inventory changes without assuming all mentioned slots are absent',async t=>{
 const {query}=conversation(t);
 assert.match(await query('盾三慧特怎么玩'),/飞盾/);
 assert.match(await query('不缺慧冲，缺慧大怎么办'),/没慧大/);
 assert.match(await query('有慧大但没有慧冲怎么办'),/缺慧冲/);
 assert.match(await query('那没出慧特但已经有慧大怎么办'),/改冰特/);
});
test('short scenario follow-ups stay inside the previous build family',async t=>{
 const {query}=conversation(t);
 assert.match(await query('盾三酒特怎么玩'),/烈酒入喉/);
 assert.match(await query('那求援呢'),/波塞冬之援/);
 assert.match(await query('那没出海大怎么办'),/没有海大/);
 assert.match(await query('那怎么转向'),/转向/);
 assert.equal(coachAnswer('那海雷呢','盾三海特')?.topic,'盾三海特海雷');
 assert.equal(coachAnswer('那耳环呢','盾三战特')?.topic,'盾三战特耳环');
 assert.equal(coachAnswer('那耳环呢','盾三慧特'),null);
});
test('comparison order survives a side choice, context switch and source request',async t=>{
 const {query}=conversation(t);
 const initial=await query('盾三猎特和慧特怎么选');
 assert.match(initial,/第一套 · 盾三猎特/);
 assert.match(initial,/第二套 · 盾三慧特/);
 const source=await query('第二套出处呢');
 assert.match(source,/BV1KDiqB6E86/);
 assert.doesNotMatch(source,/BV1mTy1BnEWC/);
 assert.match(await query('后者呢'),/盾三慧特/);
 assert.match(await query('那打冥王呢'),/反弹投矛/);
 assert.match(await query('那另一套呢'),/盾三猎特/);
 assert.match(await query('出处呢'),/BV1mTy1BnEWC/);
});
test('ambiguous reference clarifies before choosing and cannot leak across users or expiry',async t=>{
 const {query,expire}=conversation(t);
 await query('盾三慧特和猎特哪个好');
 assert.doesNotMatch(await query('第一套怎么练',7),/慧特|猎特/);
 assert.match(await query('那另一套呢'),/第一套盾三慧特.*第二套盾三猎特/);
 assert.match(await query('前者怎么练'),/慧特/);
 assert.match(await query('第二套呢'),/猎特/);
 expire();
 assert.doesNotMatch(await query('那另一套呢'),/慧特|猎特/);
});
test('a separate weapon drops the earlier pair and a missing video has no attributed source',async t=>{
 const {query}=conversation(t);
 await query('盾三慧特和猎特哪个好');
 assert.match(await query('剑二慧普怎么玩'),/剑二/);
 assert.doesNotMatch(await query('那另一套呢'),/盾三|慧特|猎特/);
 await query('盾三慧特和猎特视频笔记',3);
 assert.doesNotMatch(await query('出处呢',3),/Mysterra|BV1/);
});
test('named sources override generic prior citations without leaking other reported builds',async t=>{
 const {query}=conversation(t);
 assert.match(await query('盾三海特出处呢'),/BV1K9ovBpEkQ/);
 await query('盾三慧特和猎特哪个好');
 const source=await query('海特的出处呢');
 assert.match(source,/盾三海特.*BV1K9ovBpEkQ/);
 assert.doesNotMatch(source,/BV1KDiq|BV1mTy/);
 assert.match(await query('剑二慧普出处呢'),/BV1ty9GBJEJ8/);
 assert.match(await query('前者的数据来源'),/盾三慧特.*BV1KDiqB6E86/);
 assert.doesNotMatch(await query('海特出处呢',7),/Mysterra|BV1/);
});
test('off-topic continuations cannot inherit a build after a comparison',async t=>{
 const {query}=conversation(t);
 await query('盾三慧特和猎特哪个好');
 for(const q of ['这两套我都有','我论文的数据来源是什么','第一套怎么安装','那第二套怎么配电脑','前者如何设置路由器','第二套和另一把武器相比呢']){
  assert.equal(await query(q),'',q);
 }
 assert.match(await query('后者怎么练'),/盾三猎特/);
});
test('named source is game-specific and bare citations need conversational evidence',async t=>{
 const {query,expire}=conversation(t);
 assert.match(await query('湿婆的出处呢'),/BV1j6av6yE2L/);
 assert.doesNotMatch(await query('哈二盾三慧特出处呢'),/BV1KDiq/);
 await query('盾三战特和酒特怎么选',8);
 assert.match(await query('两套的出处呢',8),/BV1BH3yzKEYK.*BV1JwgDznEuX/);
 expire();
 assert.doesNotMatch(await query('前者的出处呢',8),/Mysterra|BV1/);
});
