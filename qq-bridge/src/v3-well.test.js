import test from 'node:test';
import assert from 'node:assert/strict';
import {wellAnswer,wellSource} from './v3-well.js';

test('specific well items retain eligibility conditions and base encounter counts',()=>{
 for(const [name,need,line] of [
  ['奇美拉肉干',/特攻.*6场/,19605],['库克罗普斯肉干',/普攻.*6场/,19583],
  ['普罗米修斯之石',/1枚投弹.*6场/,19921],['虚空捕网',/求援槽/,19733],
  ['暗夜纺锤',/装备冥界伴偶/,989],['伊克西翁之光',/混沌.*小于32/,19964]
 ]){
  const hit=wellAnswer(name+'为什么刷不到？');
  assert.match(hit.answer,need);
  assert.equal(hit.answer.split('\n').length,2);
  assert.ok(wellSource(name).includes(String(line)));
  assert.match(wellAnswer('买过还能再刷到吗',hit).answer,/不保证/);
 }
});
test('well questions clarify jerky and ignore unrelated intents',()=>{
 const context=wellAnswer('卡戎之井肉干能重复买吗');
 assert.match(context.gap,/普攻.*特攻/);
 assert.match(wellAnswer('特攻那个',context).answer,/奇美拉肉干/);
 for(const q of ['普攻那个','那肉干呢','二代奇美拉肉干怎么刷','奇美拉肉干和库克罗普斯肉干能重复买吗',
                 '二代虚空捕网叠加吗','暗夜纺锤多少钱','卡戎之井重掷要多少骰子','奇美拉肉干刷出概率']){
  assert.equal(wellAnswer(q),null,q);
 }
});

test('duplicate buffs overlap while their encounter counters stay independent',()=>{
 for(const [name,total] of [['库克罗普斯肉干','60%'],['奇美拉肉干','80%'],['普罗米修斯之石','2枚']]){
  const result=wellAnswer(name+'买两份叠加吗');
  assert.ok(result.answer.includes(total));
  assert.match(result.answer,/各自.*6场/);
  assert.match(wellSource(result.wellItem,result.wellMode),/RoomManager/);
 }
 const net=wellAnswer('虚空捕网叠加吗');
 assert.match(net.answer,/15点.*同类修正/);
 assert.doesNotMatch(net.answer,/30点/);
 assert.equal(wellAnswer('暗夜纺锤能叠加吗'),null);
 assert.equal(wellAnswer('伊克西翁之光叠加吗'),null);
 const ask=wellAnswer('肉干重复买能叠加吗');
 assert.match(wellAnswer('特攻那个',ask).answer,/80%/);
});
test('hourglass duration uses the positive list and preserves topic isolation',()=>{
 for(const name of ['奇美拉肉干','库克罗普斯肉干','普罗米修斯之石','虚空捕网']){
  const hit=wellAnswer(name+'带卡戎信物加多少');
  assert.match(hit.answer,/10场、12场、14场/);
  assert.match(wellSource(hit.wellItem,hit.wellMode),/17321/);
 }
 for(const name of ['暗夜纺锤','伊克西翁之光'])assert.match(wellAnswer(name+'带沙漏呢').answer,/不延长/);
 assert.equal(wellAnswer('带沙漏呢'),null);
 assert.equal(wellAnswer('宙斯祝福能叠加吗',wellAnswer('虚空捕网叠加吗')),null);
});
test('hourglass timing distinguishes a shop preview from a purchased effect',()=>{
 const active=wellAnswer('奇美拉肉干带骨头沙漏能持续几场');
 assert.match(wellAnswer('买完再戴呢',active).answer,/不会.*补时/);
 assert.match(wellAnswer('换下来呢',active).answer,/不会缩短/);
 assert.match(wellAnswer('先开井再戴呢',active).answer,/重新打开.*重算/);
 assert.match(wellAnswer('买前换下骨头沙漏呢').answer,/买前换下沙漏就没有加成/);
 assert.match(wellAnswer('买完再戴骨头沙漏能补时吗').answer,/不会.*补时/);
 assert.match(wellAnswer('伊克西翁之光买完再戴沙漏呢').answer,/不延长/);
 assert.equal(wellAnswer('那换下来呢'),null);
 assert.equal(wellAnswer('把雅典娜信物换下来呢',active),null);
 assert.equal(wellAnswer('二代买完再戴沙漏呢'),null);
});
test('main encounter duration does not count ordinary shops or a secondary challenge',()=>{
 const prev=wellAnswer('卡戎之井虚空捕网有什么条件');
 for(const text of ['过商店会扣次数吗','额外挑战也算吗','那首领战呢']){
  const hit=wellAnswer(text,prev);
  assert.match(hit.answer,/非战斗房不扣.*首领战.*扣1场.*额外挑战不会再扣/);
  assert.match(wellSource(hit.wellItem,hit.wellMode),/RoomManager.*3617/);
 }
});
