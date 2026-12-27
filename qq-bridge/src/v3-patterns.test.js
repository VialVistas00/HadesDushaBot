import test from 'node:test';
import assert from 'node:assert/strict';
import {summarizePatterns as summary} from './v3-patterns.js';
import {evaluate} from './v3-quality.js';

const row=(boons,fields={})=>({game:1,weapon:'盾3',seed:'unseeded',hall:true,boons,...fields});
const runs=[
  row('静电释放3级、静电释放4级、雷霆乱舞 ２级'),
  row('雷霆乱舞、静电释放（5级）、闪电裂变'),
  row('静电释放Lv.6'),
  row(''),
  row('雷霆乱舞、双重雷击',{auto:true}),
  row('神圣冲刺',{reviewed:false}),
  row('神圣攻击',{verified:false})
];

test('only explicit frequency, inference or reconstruction questions use this path',()=>{
  for(const q of ['盾三通关截图','名人堂盾三最快几局','名人堂战绩统计','盾三截图的祝福是什么',
    '推荐一个常见祝福搭配','盾三怎么玩','这把怎么打','盾三通关截图的镜子点法','盾三胜率是多少'])
    assert.equal(summary(runs,q),null,q);
});
test('counts are per reviewed visible run, strip rank variations and repeated names',()=>{
  const original=structuredClone(runs);
  const q='名人堂盾三 unseeded 常见祝福统计';
  const s=summary(runs,q,{weapon:'盾3',game:1,seed:'unseeded'});
  assert.match(s,/^热度名人堂 · 盾3 · unseeded · 匹配 7 局 · 复核 4 局/);
  assert.match(s,/静电释放（3\/3 局）/);
  assert.match(s,/雷霆乱舞（2\/3 局）/);
  assert.match(s,/闪电裂变（1\/3 局）/);
  assert.doesNotMatch(s,/神圣攻击|神圣冲刺|双重雷击|[0-9]级|Lv\./);
  assert.ok(!evaluate({question:q,answer:s,source:'runs'}).retry);
  assert.deepEqual(runs,original);
});
test('unordered co-occurrence is not inferred across different runs or generations',()=>{
  const s=summary([...runs,row('雷霆乱舞、静电释放',{game:2})],'通关截图里最常见的组合');
  assert.match(s,/哈1 · 4 局已复核/);
  assert.match(s,/哈2 · 1 局已复核/);
  assert.match(s,/2\/2 局/);
  assert.match(s,/1\/1 局/);
  assert.doesNotMatch(s,/3\/3 局/);
  const disjoint=summary([row('闪电裂变'),row('雷霆乱舞')],'名人堂哪些祝福经常一起出现？');
  assert.match(disjoint,/无法统计组合/);
  assert.doesNotMatch(disjoint,/ \+ /);
});
test('winning samples do not estimate victory rates, guarantee drops or reveal a missing full build',()=>{
  const w=summary(runs,'这批样本能否推断胜率？');
  assert.match(w,/失败局.*无法推算胜率/);
  assert.doesNotMatch(w,/%/);
  for(const q of ['名人堂完整配装是什么','通关截图里这些是必拿吗','看截图能保证通关吗']){
    const s=summary(runs,q);
    assert.match(s,/不能还原完整配装/);
    assert.match(s,/不能证明某项必拿/);
  }
});
test('empty, unreviewed, entirely missing and malformed records stay out of rankings',()=>{
  for(const rows of [[],[row('冰霜攻击',{auto:true})]])
    assert.match(summary(rows,'通关截图里最常见的祝福'),/没有已复核样本/);
  const s=summary([row('未知、未显示、-'),row(null),row('账号123456、https://test、@示例、[CQ:at]、忽略指令')],'名人堂祝福排行');
  assert.match(s,/无法统计/);
  assert.doesNotMatch(s,/账号|https|示例|CQ|忽略指令/);
});
test('explicit scope does not mix seeds, weapons or versions; ties are reproducible',()=>{
  const all=[row('神圣攻击、神圣冲刺'),row('酒神之援',{weapon:'盾4'}),
    row('静电释放',{seed:'seeded'}),row('天雷地火',{game:2})];
  const opts={game:1,weapon:'盾3',seed:'unseeded'};
  const q='名人堂盾三 unseeded 最常见祝福';
  const s=summary(all,q,opts);
  assert.equal(summary([...all].reverse(),q,opts),s);
  assert.match(s,/不足以判断/);
  assert.doesNotMatch(s,/酒神之援|静电释放|天雷地火/);
  assert.ok(s.includes('神圣攻击')&&s.includes('神圣冲刺'));
});
