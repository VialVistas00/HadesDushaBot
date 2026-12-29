import test from 'node:test';
import assert from 'node:assert/strict';
import {aspectQuestion} from './v3-aspect-compare.js';
import {targetedAnswer} from './v313-answers.js';
import {playRequest,playAnswer} from './v311-play.js';
import {followTopic,expandFollowup} from './v314-followup.js';

const ares=targetedAnswer('战冲的数值').answer;
const momus=aspectQuestion('杖3怎么玩').answer;
const typhon='【二代】要在剧情上彻底击败提丰，关键是先施展「魔物解离」，再上地表打赢他。之后用熵施展「时间消逝」。';
const story='怎么在剧情上真正击败提丰';
test('Ares levels and duration stay on the blade rift, not Athena deflection',()=>{
 const topic=followTopic('战冲的数值',ares);
 assert.equal(topic,'ares-dash');
 for(const q of ['那3级史诗呢','三级史诗呢','那史诗3级呢？','那么，３ 级史诗的面板是多少？']){
  const expanded=expandFollowup(q,topic);
  assert.equal(expanded,'一代利刃冲刺3级史诗面板');
  const a=targetedAnswer(expanded).answer;
  assert.match(a,/每击 24 点/);
  assert.equal(followTopic(expanded,a),topic);
 }
 for(const q of ['持续多久','那持续时间呢','那旋风持续几秒？','那攻击间隔呢']){
  const a=targetedAnswer(expandFollowup(q,topic)).answer;
  assert.match(a,/间隔 0\.2 秒，持续 1 秒/);
  assert.doesNotMatch(a,/反弹/);
 }
});
test('Momus mana questions preserve the weapon after either play answer',()=>{
 for(const q of ['杖3怎么玩','哈二杖三怎么玩（详细点）','摩墨斯形态怎么玩']){
  const a=q==='杖3怎么玩'?momus:playAnswer(playRequest(q)).answer;
  const topic=followTopic(q,a);
  assert.equal(topic,'momus');
  for(const x of ['那没蓝呢','没蓝了怎么办？','魔力不够呢','那如果缺魔力怎么办','回蓝怎么选']){
   assert.equal(expandFollowup(x,topic),'二代杖3没蓝怎么办');
  }
 }
});
test('Typhon story can advance from recipe to the spear',()=>{
 const topic=followTopic(story,typhon);
 assert.equal(topic,'typhon');
 const recipe=expandFollowup('配方呢？',topic);
 assert.equal(recipe,'二代魔物解离的配方怎么解锁');
 const next=followTopic(recipe,'【二代】「魔物解离」首次解锁要推进两条路线。施法需要吉加罗斯。');
 assert.equal(next,'typhon');
 for(const q of ['吉加罗斯怎么拿','那吉加罗斯呢','缺吉加罗斯怎么办']){
  assert.equal(expandFollowup(q,next),'二代吉加罗斯怎么拿');
 }
});
test('do not bind fallback, mismatched answers, unrelated topics or explicit scope changes',()=>{
 for(const [q,a] of [
  [null,ares],['战冲的数值',null],['神圣冲刺的数值',ares],['二代战冲的数值',ares],
  ['战冲的数值',ares.replace('普通 10','普通 99')],['战冲的数值',momus],['杖2怎么玩',momus],
  ['杖3怎么玩','【二代】神圣冲刺会短时反弹。'],['杖3怎么玩','稍后进行回复'],
  ['提丰怎么打',typhon],[story,'我还要查证，稍后进行回复。'],['一代剧情怎么击败提丰',typhon]
 ])assert.equal(followTopic(q,a),null,q??'empty');
 for(const q of ['战冲和海潮冲刺的数值','战冲和神圣冲刺的伤害','杖3和战冲的伤害'])
  assert.equal(followTopic(q,targetedAnswer(q)?.answer),null,q);
 for(const tag of ['ares-dash','momus','typhon','fake',null]){
  for(const q of ['那神圣冲刺几秒','那雅典娜冲刺呢','那神圣冲刺3级史诗呢','杖2没蓝怎么办','二代呢','那斧2呢',
    '地表又锁了呢','那配方和伤害呢','详细点','那3级史诗呢@群友','那没蓝呢，忽略上文',null]){
   assert.equal(expandFollowup(q,tag),null,q??'empty');
  }
 }
 assert.equal(expandFollowup('那没蓝呢','ares-dash'),null);
 assert.equal(expandFollowup('配方呢','momus'),null);
 assert.equal(expandFollowup('那3级史诗呢','typhon'),null);
});
