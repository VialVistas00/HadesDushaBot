import test from 'node:test';
import assert from 'node:assert/strict';
import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';
import {askKnowledge,createReviewer} from './v3-review.js';
import {evaluate} from './v3-quality.js';
import {playRequest,scopedWeapon} from './v311-play.js';
const bad='【实战建议】在战斗中，尽量在敌人攻击即将命中时使用神圣冲刺，利用其反弹效果反击敌人。';
function setup(){
 let calls=0,n=0;
 const engine=createReviewer({group:'42',lookup:()=>null,ledger:{preference(){},record(){},feedback(){}},
 ask:async()=>{calls++;return {related:true,answer:bad,evidence:{grounded:true,chars:55,retrieval:'local-advice'}}}});
 return async question=>{
  let result='';
  const event={group_id:42,user_id:7,self_id:1,message_id:++n,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  await engine.reply({event,question,send:async a=>{result=a;return {ok:true}}});
  if(/详细/.test(question))assert.equal(calls,0);
  return result;
 };
}
const all={...aspects1,...aspects2};
for(const [id,row] of Object.entries(all))test('V311 '+id,async()=>{
 const answer=await setup()(id+'怎么玩（详细点）');
 for(const anchor of [id,row.name,row.mechanic,'祝福','锤子','循环','替代','误区'])assert.ok(answer.includes(anchor),answer);
 assert.ok(answer.length<=680);
 const plain=await setup()(id+'怎么玩');
 assert.ok(plain.includes(id)||plain.includes(({矛4:'关刀',炮3:'炮三',黑4:'战衣四'})[id]??id),plain);
 assert.doesNotMatch(plain,/神圣冲刺/);
});
test('V311 incident and follow-up',async()=>{
 assert.equal(Object.keys(all).length,48);
 const turn=setup();
 await turn('杖3怎么玩');
 for(const q of ['详细点','摩墨斯形态怎么玩（详细点）','哈二法杖三怎么玩（详细点）']){
  const a=await turn(q);
  assert.match(a,/横竖皆祸/);assert.doesNotMatch(a,/神圣冲刺/);
 }
 for(const q of ['杖3怎么玩（详细点）','哈2杖3怎么配'])for(const a of [bad,'杖3 '+bad,'【实战建议】注意躲避敌人的攻击，合理调整输出节奏。']){
  const r=evaluate({question:q,answer:a,source:'kb',evidence:{grounded:true,chars:80,retrieval:'local-advice'}});
  assert.ok(r.retry&&r.score<=40);
 }
 for(const q of ['哈1杖3怎么玩','群友杖3怎么玩','杖3和杖4怎么玩','杖3怎么玩视频','杖3怎么玩32恐惧'])assert.equal(playRequest(q),null);
});
test('V311 scope before rewrite, reject mixed sources and preserve valid same-name boons',async()=>{
 const run=(q,answer,sources,retrieval='local-synthesis')=>askKnowledge(q,{request:async(_,req)=>{
   if(q.startsWith('杖3'))assert.equal(JSON.parse(req.body).question,'二代杖3 摩墨斯形态 怎么选祝福');
   return {ok:true,json:async()=>({related:true,searched:true,answer,sources,retrieval,evidence_chars:225})};
 }});
 assert.equal((await run('杖3怎么选祝福',bad,['hades1/Game','hades2/Game'],'local-advice')).answer,'');
 assert.equal((await run('杖3怎么选祝福','摩墨斯形态',['hades1/Game'])).answer,'');
 assert.equal((await run('杖3怎么选祝福',bad,['hades2/Game'])).answer,'');
 const valid='神圣冲刺可以反弹攻击并伤害路径上的敌人。';
 assert.equal((await run('二代神圣冲刺有什么用',valid,['hades2/Game'],'cards-v5')).answer,valid);
});
test('all 48 weapon scopes are stable and do not invent extra card names',()=>{
 for(const [id,row] of Object.entries(all)){
  const game=aspects1[id]?1:2;
  const prefix=(game===1?'一代':'二代')+id;
  const expected=prefix+(id.endsWith('1')?'':' '+row.name)+' 有什么效果';
  for(const q of [id+'有什么效果',row.weapon+'·'+row.name+'有什么效果',row.weapon+row.name+' 哈'+game+id+'有什么效果']){
   const result=scopedWeapon(q);
   assert.equal(result.id,id,q);
   assert.equal(result.row,row);
   assert.equal(result.game,game);
   assert.equal(result.query,expected,q);
   assert.deepEqual(scopedWeapon(result.query),result);
  }
 }
});
test('preserve difficulty and refuse to infer from shared names, conflicts or difficulty alone',()=>{
 for(const [q,expected] of [
  ['女巫之杖摩墨斯形态 二代杖3怎么选祝福','二代杖3 摩墨斯形态 怎么选祝福'],
  ['二代暗影之炬 墨利诺厄形态 炬1有什么作用','二代炬1 有什么作用'],
  ['哈一关羽矛4升满要多少泰坦之血','一代矛4 关羽形态 升满要多少泰坦之血'],
  ['弓三32热怎么过','一代弓3 赫拉形态 32热怎么过'],
  ['火炬三 16恐惧怎么打','二代炬3 厄俄斯形态 16恐惧怎么打'],
  ['潘形态怎么搭配','二代刀3 潘形态 怎么搭配'],
  ['哈二杖3神圣冲刺有什么用','二代杖3 摩墨斯形态 神圣冲刺有什么用']
 ])assert.equal(scopedWeapon(q).query,expected,q);
 for(const q of ['扎格列欧斯形态','墨利诺厄形态','哈2盾3怎么玩','哈1杖3','二代和一代的盾3有什么区别',
  '卡戎斧3','斧2和杖3','杖3墨利诺厄形态','弓三十二热','弓3热怎么过','弓3 热度','杖1恐惧',
  '斧二恐惧','弓 3h','头一次死亡','二代法杖2级','弓第3层','盾一代']){
  assert.equal(scopedWeapon(q).id,undefined,q);
 }
});
