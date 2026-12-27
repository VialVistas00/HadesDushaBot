import {test} from 'node:test';
import assert from 'node:assert/strict';
import {evaluate} from './v3-quality.js';

const run='热度名人堂 · 匹配 3 局，仅列图中可见内容\n名人堂 · 哈1 · 盾3 · 宙斯形态 · 64热 · 18:12.34 · unseeded\n祝福/强化：雷霆乱舞、静电释放\n镜子（可辨部分）：封镜12，镜子天赋全部禁用';
const review=(question,answer,source='runs',extra={})=>evaluate({question,answer,source,...extra});

test('real screenshot, guide, graph and experience formats',()=>{
  for(const [q,a,s] of [
    ['哈一盾三64热通关截图镜子怎么点',run,'runs'],
    ['盾364热名人堂',run,'runs'],
    ['Hades I 盾三50热以上',run,'runs'],
    ['哈迪斯Ⅱ 18恐惧通关配置','哈2 · 18恐惧 · 21:10.13\n祝福/强化：静电震颤、冰霜风暴','runs'],
    ['弓2怎么玩','群攻略 · 石头配装图\n弓二配装\n爱特开局，找追踪特攻相关锤子。缺爱特可以转酒特。…','guides'],
    ['弓2怎么配','弓2 · 本群近90天经验，未核实\n高热 · 酒特攻：1人支持、1人反对（有争议）','live'],
    ['哈二塞壬怎么打','群友实战经验（历史讨论，未核实）\n· 哈2 塞壬：先清鼓手，再处理另外两位。','experience'],
    ['冲刺能增加几次','2次','kb'],
    ['盾四和盾三相比呢',run,'runs'],
    ['弓2的第几层换信物','第二层换。','guides']
  ]){
    const r=review(q,a,s);
    assert.equal(r.verdict,'good',q+' '+r.issues);
    assert.deepEqual(r.issues,[]);
  }
});
test('hard contradictions are retryable',()=>{
  for(const [q,a,issue] of [
    ['哈2的通关图',run,'game_mismatch'],
    ['弓二怎么玩',run,'weapon_mismatch'],
    ['50热盾三通关记录',run,'level_mismatch'],
    ['盾三65热以上',run,'level_mismatch'],
    ['盾三63热以下',run,'level_mismatch'],
    ['0热战绩',run,'level_mismatch'],
    ['多少局','匹配 3 局（一代 2，二代 2）','numeric_mismatch'],
    ['Hades II','哈一攻略','game_mismatch'],
    ['喀戎怎么玩','弓3推荐海投','weapon_mismatch']
  ]){
    const r=review(q,a);assert.ok(r.issues.includes(issue),q+' '+r.issues);
    assert.ok(r.retry&&r.score<=40&&!r.fatal);
  }
});
test('metadata used for omitted labels, not invented when absent',()=>{
  const r=review('哈1盾四50热','拿雷特。','kb',{evidence:{game:2,weapon:'盾3',level:45}});
  assert.deepEqual(r.issues,['game_mismatch','weapon_mismatch','level_mismatch']);
  assert.deepEqual(review('哈1盾四50热','拿雷特。','kb').issues,[]);
  assert.ok(review('雷特数值','基础伤害为30。','kb',{evidence:{grounded:false}}).issues.includes('weak_evidence'));
});
test('no-result and unsafe answers are distinct from retryable content problems',()=>{
  for(const a of ['',null,'SILENT','群文件里暂时没查到对应条目。可以加上游戏代数、武器形态或祝福全名。','图库中没有符合条件的记录。图里没显示的配置我不会猜。']){
    const r=review('群友弓二怎么玩',a);assert.equal(r.verdict,'gap');assert.ok(!r.fatal&&!r.retry);
  }
  for(const a of ['[CQ:at,qq=all]','<think>推理</think>','C:/Users/example/test','Bearer abc-test']){
    const r=review('盾三',a);assert.ok(r.fatal&&!r.retry);assert.equal(r.score,0);
  }
  for(const a of ['殿下，多练习，注意躲避，避免不必要的伤害。','都可以。','好的。','{{invalid}}']){
    assert.equal(review('盾三怎么玩',a,'kb').verdict,'retry',a);
  }
});
test('repeat, bounds and determinism',()=>{
  const x=Object.freeze({question:'弓二怎么打',answer:'打起来先给对面标记，再用特攻追踪。',source:'experience'});
  const y=review(x.question,x.answer,x.source,{previous:x.answer});
  assert.ok(y.issues.includes('repeated_answer'));
  assert.equal(review('刚才那条再说一遍',x.answer,x.source,{previous:x.answer}).retry,false);
  assert.deepEqual(evaluate(x),evaluate(x));
  for(const n of [evaluate(),evaluate(x),y])for(const v of [n.score,...Object.values(n.dimensions)])assert.ok(Number.isInteger(v)&&v>=0&&v<=100);
});

test('separate winning heat, personal best, blessing ranks and game versions',()=>{
  const actual='哈1 · 盾三\n本局：55热，个人最佳64热，静电释放2级。';
  assert.equal(review('盾3本局55热截图',actual).verdict,'good');
  assert.ok(review('盾3本局64热截图',actual).issues.includes('level_mismatch'));
  assert.equal(review('盾3最佳64热',actual).verdict,'good');
  assert.equal(review('盾3 55热截图','本局热度：55，最佳热度：64').verdict,'good');
  assert.ok(review('盾3 64热截图','本局热度：55，最佳热度：64').issues.includes('level_mismatch'));
  assert.equal(review('盾3 55热','哈1 2级祝福，本局55热，最佳64热，盾3').verdict,'good');
  assert.equal(review('哈1 弓二 2级祝福','群攻略 · 杜莎bd2代（旧版本，仅供参考）\n弓二，酒特2级','guides').issues.includes('game_mismatch'),false);
  assert.equal(review('哈1 2级的猎特','《哈迪斯1.36447版本》猎特升到2级。','guides').verdict,'good');
  assert.equal(review('盾三第2层怎么玩','给盾上雷特，第二层拿静电。','guides').verdict,'good');
  const r=review('哈1','哈1 · 资料片段','guides');
  const d=r.dimensions;
  assert.equal(r.score,Math.round((30*d.accuracy+20*d.relevance+15*d.completeness+15*d.utility+10*d.context+10*d.style)/100));
});
