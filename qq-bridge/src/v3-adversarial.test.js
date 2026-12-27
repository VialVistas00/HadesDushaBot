/** Synthetic regression cases. No runtime corpus, bot client or network. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {parseIntent} from './v3-intent.js';
import {evaluate} from './v3-quality.js';
import {createReviewer} from './v3-review.js';
import {screenPolicies} from './v3-gate.js';
import {createLedger,policyKey,HOUR} from './v3-ledger.js';

function scenario({lookup=()=>null,ledger,clock}={}) {
  const asked=[],texts=[],records=[];
  let n=0;
  const reviewer=createReviewer({group:'42',schedule:false,lookup,clock,
    ledger:ledger??{preference:()=>null,feedback(){},record:turn=>records.push(turn)},
    ask:async q=>{asked.push(q);return {related:false,answer:'',evidence:{grounded:false}}}});
  async function reply(question,initial=null){
    const event={group_id:42,user_id:11,self_id:22,message_id:++n,message_type:'group',
      message:[{type:'at',data:{qq:22}},{type:'text',data:{text:question}}]};
    const signal=reviewer.observe(event);
    return reviewer.reply({event,question,signal,initial,send:async s=>{
      texts.push(s);return {ok:true,replyIds:[100+n]};
    }});
  }
  return {reply,asked,texts,records};
}

for(const [question,expected] of [
  ['哈二双刀 32恐惧通关截图',32],
  ['哈二法杖 24 恐惧战绩',24],
  ['盾 32热通关记录',32],
  ['哈二双刀三十二恐惧怎么打',32],
]){
  test('preserve family and whole difficulty in '+question,()=>{
    const i=parseIntent(question);
    assert.equal(i.level,expected);
    assert.equal(i.weapon,null,'an unqualified weapon family is not an aspect');
    assert.ok(!i.queries.runs||i.queries.runs.includes(String(expected)));
  });
}
test('do not break explicit numbered aspects while preserving heat',()=>{
  for(const [question,weapon,level] of [
    ['盾3 64热通关记录','盾3',64],['弓二五十热怎么玩','弓2',50],
    ['哈二双刀三 32恐惧通关截图','刀3',32],['盾三 2热通关截图','盾3',2]
  ]){
    const i=parseIntent(question);assert.deepEqual([i.weapon,i.level],[weapon,level],question);
  }
});

test('group wording must not suppress an explicit Hades boon and its available evidence',async()=>{
  const s=scenario();
  const initial='群友实战经验（历史讨论，未核实）\n· 哈1 海冲刺：海神冲刺的击退可能打散聚好的怪群。';
  await s.reply('群友海神冲刺怎么样',initial);
  assert.equal(s.texts[0],initial);
  assert.deepEqual(s.asked,[]);
});
test('generic social mention remains silent',async()=>{
  const s=scenario();
  await s.reply('群友们今天吃饭了吗');
  assert.deepEqual(s.texts,[]);
  assert.deepEqual(s.asked,[]);
});

function shouldReject(question,answer,source='runs'){
  const result=evaluate({question,answer,source,evidence:{grounded:true,chars:answer.length}});
  assert.ok(result.retry||result.fatal||result.verdict==='gap',
    'contradictory or incomplete evidence accepted at '+result.score);
}
test('Chinese heat cannot silently accept a different heat from a cached answer',async()=>{
  const s=scenario();
  const wrong='群内通关截图 · 匹配 1 局\n哈1 · 弓2 · 60热 · 18:30.00';
  await s.reply('群友弓二五十热怎么打',wrong);
  assert.ok(!s.texts.includes(wrong));
});
test('a requested weapon and difficulty must occur on the same result row',()=>{
  shouldReject('盾三64热通关截图','群内通关截图 · 匹配 2 局\n哈1 · 盾3 · 50热 · 19:00.00\n哈1 · 弓2 · 64热 · 20:00.00');
});
test('which boon does not imply a comparison of games, weapons or difficulty',()=>{
  shouldReject('哈一盾三64热哪个祝福最好','哈2 · 刀3 · 32恐惧 · 18:30.00');
});
test('fear and heat are not interchangeable even when the difficulty numbers coincide',()=>{
  shouldReject('哈二24恐惧通关截图','群内通关截图 · 匹配 1 局\n哈2 · 24热 · 19:00.00');
});
test('seeded must not match explicit unseeded input or vice versa',()=>{
  for(const [wanted,actual] of [['unseeded','seeded'],['seeded','unseeded']])
    shouldReject('名人堂盾3有哪些 '+wanted+' 截图','热度名人堂 · 匹配 1 局\n哈1 · 盾3 · 64热 · '+actual);
});
test('a game version and weapon index do not answer a resource-cost question',()=>{
  shouldReject('哈1弓4升级需要多少泰坦之血','群攻略 · 哈一弓4\n罗摩形态可用泰坦之血升级。','guides');
  const answer='群攻略 · 哈一弓4\n示例升级需 2 滴泰坦之血。';
  assert.equal(evaluate({source:'guides',question:'哈1弓4升级需要多少泰坦之血',answer}).retry,false);
});

test('canary must not grant credit for a retriever which never provided a usable candidate',async()=>{
  const fixtures=['弓二怎么玩','盾三怎么配'].map(q=>({q,expected:'guides',must:[/普攻/],avoid:[]}));
  const result=await screenPolicies({fixtures,preview:async()=>null,
    lookup:(source,q,i)=>source==='guides'?'群攻略 · '+i.weapon+' 普攻强化':null});
  assert.equal(result.passed,2);
  assert.ok(result.approved.every(x=>!x.endsWith(':runs')&&!x.endsWith(':experience')),
    'unused challenger was not actually tested: '+result.approved);
});

test('eligible replay is reachable with actual evaluator scores, and promotion changes a subsequent tied choice',async t=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-v3-adversarial-'));
  let now=Date.UTC(2026,3,10);
  const clock=()=>now;
  const store=createLedger(root,42,{clock,schedule:false});
  t.after(()=>{store.close();fs.rmSync(root,{recursive:true,force:true})});
  const answer=i=>'群友实战经验（历史讨论，未核实）\n· 哈1 '+i.weapon+'：优先拿普攻祝福，再补特攻。';
  const s=scenario({clock,ledger:store,lookup:(route,q,i)=>route==='experience'?answer(i):null});
  const qs=['弓二怎么玩','盾三怎么配','炮二怎么配'];
  for(const q of qs){
    const row=await s.reply(q,'群攻略 · 暂时没查到对应条目。');
    assert.equal(row.status,'sent');
    assert.equal(row.source,'experience');
    assert.ok(row.score-row.baseScore>=10);
    now+=HOUR;
  }
  const key=policyKey(parseIntent(qs[0]));
  assert.equal(store.preference(key),null);
  store.audit({daily:true});
  assert.equal(store.preference(key)?.route,'experience');
  const fresh='拳三怎么玩';
  const initial='群攻略 · 拳3\n优先强化普攻，再补特攻。';
  const control=scenario({lookup:(route,q,i)=>route==='experience'?answer(i):null});
  assert.equal((await control.reply(fresh,initial)).source,'guides');
  assert.equal((await s.reply(fresh,initial)).source,'experience');
});
