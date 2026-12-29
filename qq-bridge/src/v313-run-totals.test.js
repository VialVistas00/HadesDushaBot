import test from 'node:test';
import assert from 'node:assert/strict';
import {evaluate} from './v3-quality.js';

const review=(question,one,two,details,total=one+two)=>evaluate({
  question,source:'runs',
  answer:'群内通关截图 · 匹配 '+total+' 局（一代 '+one+'，二代 '+two+'），仅列图中可见内容\n'+details
});

test('zero matches for the other edition do not block an aspect histogram',()=>{
  for (const [q,a,b,details] of [
    ['剑1通关战绩统计',6,0,'50热 5局、0热 1局'],
    ['盾三通关战绩统计',2,0,'未辨清 2局'],
    ['杖3通关战绩统计',0,2,'20恐惧 2局']
  ])assert.deepEqual(review(q,a,b,details).issues,[],q);
});

test('edition, total, weapon and detail guards still apply to histogram answers',()=>{
  const q='盾3通关战绩统计';
  for (const [result,issue] of [
    [review(q,1,1,'50热 1局、20恐惧 1局'),'game_mismatch'],
    [review(q,0,2,'未辨清 2局'),'game_mismatch'],
    [review(q,2,0,'二代 20恐惧 2局'),'game_mismatch'],
    [review(q,2,0,'盾4 50热 2局'),'weapon_mismatch'],
    [review(q,2,0,'50热 2局',3),'numeric_mismatch']
  ]){
    assert.ok(result.issues.includes(issue),result.issues.join(','));
    assert.ok(result.retry&&result.score<=40);
  }
});
