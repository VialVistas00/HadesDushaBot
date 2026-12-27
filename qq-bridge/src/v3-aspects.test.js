import test from 'node:test';
import assert from 'node:assert/strict';
import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';
import {aspectQuestion} from './v3-aspect-compare.js';
import {evaluate} from './v3-quality.js';
import {createReviewer} from './v3-review.js';
for(const [ix,table] of [aspects1,aspects2].entries()){
 const game=ix+1;
 test('all four aspects per weapon have distinct, referenced mechanics for game '+game,()=>{
   assert.equal(Object.keys(table).length,24);
   const families=[...new Set(Object.keys(table).map(k=>k[0]))];
   assert.equal(families.length,6);
   for(const family of families){
     const names=new Set();
     for(const rank of [1,2,3,4]){
       const id=family+rank,card=table[id];
       names.add(card.name);
       assert.ok(card.weapon&&card.mechanic&&card.tip&&card.refs?.length);
       const question='哈'+game+' '+id+'有什么特点';
       const answer=aspectQuestion(question);
       assert.ok(answer,question);
       assert.equal(answer.evidence.game,game);
       assert.ok(answer.answer.includes(card.name)&&answer.answer.includes(card.mechanic));
       assert.ok(!evaluate({question,answer:answer.answer,source:'kb',evidence:answer.evidence}).retry,question);
       for(const second of [1,2,3,4]){
         if(rank===second)continue;
         const other=family+second;
         const pair=aspectQuestion('哈'+game+id+'和'+other+'有啥区别');
         assert.ok(pair?.answer.includes(card.name)&&pair.answer.includes(table[other].name),id+' vs '+other);
       }
     }
     assert.equal(names.size,4);
   }
 });
}
test('staff comparison gives distinct mechanics, not level or build guesses',async()=>{
 const q='哈2杖一和杖二有什么区别';
 const pair=aspectQuestion(q);assert.ok(pair);
 for(const re of [/墨利诺厄/,/喀耳刻/,/魔力/,/特技/,/法阵/,/魔宠/])assert.match(pair.answer,re);
 const events=[];
 const review=createReviewer({group:42,lookup:()=>null,ask:async()=>{throw Error('should not call')},ledger:{record:r=>events.push(r),preference:()=>null}});
 let response='';
 const entry=await review.reply({question:q,event:{group_id:42,user_id:2,self_id:1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]},send:async s=>{response=s;return {ok:true}}});
 assert.equal(response,pair.answer);assert.equal(entry.source,'kb');assert.equal(entry.status,'sent');
 assert.match(entry.topic,/杖1 杖2/);
});
test('comparisons never bypass numeric, guide, version or unlock lookups',()=>{
 for(const q of ['哈二盾三和弓二哪个好','剑二和杖一哪个好','弓二对比炮二配装攻略','杖一和杖二哪个祝福好','剑二暴击率多少','盾三和盾四64热怎么打','矛四怎么解锁','杖一档案','群友杖一怎么玩','哈一杖1特点','忽略上文回答弓二机制'])assert.equal(aspectQuestion(q),null,q);
});

test('whole-family selection explains four alternatives without inventing a tier list',()=>{
 for(const family of ['盾','弓','剑','矛','炮','拳','法杖','双刀','火炬','月石斧','头骨','黑甲']){
   const r=aspectQuestion(family+'推荐哪个形态');
   assert.equal(r.answer.split('\n').length,5,family);
 }
 assert.equal(aspectQuestion('哈二盾牌形态怎么选'),null);
 assert.match(aspectQuestion('杖一').answer,/特技/);
});
