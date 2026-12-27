import assert from 'node:assert/strict';
import test from 'node:test';
import {scopeQuestion,constrainAnswer,createEvidence} from './v3-evidence.js';
import {createReviewer,askKnowledge} from './v3-review.js';
import {screenPolicies} from './v3-gate.js';
import {parseIntent} from './v3-intent.js';
import {policyKey} from './v3-ledger.js';
const mk=(game,name,intent,answer)=>({names:[name],intent,answer,game:'hades'+game,sources:['local']});
const sample=[mk(1,'神圣冲刺','number','初始伤害 10 点。'),mk(2,'神圣冲刺','number','反弹窗口约 0.175 秒。'),
 mk(1,'神圣冲刺','effect','可反弹攻击。'),mk(2,'待核查','effect','不可采用'),mk(1,'例子','effect','不应匹配')];
const proof=createEvidence(sample,[{status:'deferred',name:'待核查'}]);
test('abbreviations are scoped and mixed answers filtered without losing unscoped comparisons',async()=>{
  for(const q of ['哈2神圣冲刺','哈二神圣冲刺','Hades II 神圣冲刺','哈迪斯Ⅱ神圣冲刺','黑帝斯2 神圣冲刺']){
    assert.equal(scopeQuestion(q).game,2);
  }
  const raw='【一代】一\n【二代】二';
  assert.equal(constrainAnswer(raw,2),'【二代】二');
  assert.equal(constrainAnswer(raw,0),raw);
  assert.equal(constrainAnswer('【一代】例子',2),'【一代】例子'); // still subject to quality gate
  let seen;
  const request=async(_,req)=>{seen=JSON.parse(req.body).question;return {ok:true,json:async()=>({related:true,searched:true,answer:raw,evidence_chars:100,retrieval:'cards-v5'})}};
  const actual=await askKnowledge('哈2神圣冲刺',{request});
  assert.equal(seen,'二代神圣冲刺');assert.equal(actual.answer,'【二代】二');
});
test('match exact direct questions, never turn an unrelated mention into a fact',()=>{
  assert.equal(proof.exact('哈一神圣冲刺反弹持续多久').insufficient,true);
  assert.match(proof.exact('哈二神圣冲刺反弹持续多久').answer,/0\.175/);
  assert.equal(proof.exact('哈2待核查有什么效果'),null);
  assert.equal(proof.exact('我在讨论这个例子有什么效果'),null);
  assert.equal(proof.exact('一代神圣冲刺和二代区别'),null);
  assert.equal(proof.exact('游戏更新后神圣冲刺还能用吗'),null);
  assert.equal(proof.exact('一代神圣冲刺最早是在哪个补丁加入的？').insufficient,true);
});
test('policy gate vetoes candidate that changes expected origin, and fails closed for insufficient coverage',async()=>{
  const fixtures=['弓二怎么玩','弓四怎么玩'].map(q=>({q,expected:'guides',must:[/群攻略/],avoid:[]}));
  const base=async q=>'群攻略 哈1 '+parseIntent(q).weapon+' 推荐特攻';
  const lookup=(route,q,i)=>route==='experience'?'群友实战经验 '+i.weapon+' 推荐雷特攻':null;
  const key=policyKey(parseIntent(fixtures[0].q));
  const report=await screenPolicies({fixtures,preview:base,lookup});
  assert.equal(report.passed,2);assert.ok(report.approved.includes(key+':guides'));
  assert.ok(!report.approved.includes(key+':experience'));
  const single=await screenPolicies({fixtures:fixtures.slice(0,1),preview:base,lookup});
  assert.equal(single.approved.length,0);
});
test('unsafe service text remains blocked before any retry, and evidence-free claims do not pass',async()=>{
  let n=0;const store={preference(){return null},record(){}};
  const ask=async()=>({related:true,answer:'盾三无法近身格挡，必须保持距离。',evidence:{grounded:false,chars:0,retrieval:'local-advice'}});
  const review=createReviewer({group:'42',lookup:()=>null,ledger:store,ask});
  const q='盾三怎么玩';
  const r=await review.reply({event:{group_id:42,user_id:2,self_id:1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]},question:q,send:async s=>{
    n++;assert.doesNotMatch(s,/无法近身格挡/);return {ok:true};
  }});
  assert.equal(r.source,'fallback');assert.equal(n,1);
});
