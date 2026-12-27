import assert from 'node:assert/strict';
import {parseIntent} from './v3-intent.js';
import {queryRuns} from './hades-runs.js';
import {findExperience} from './hades-experience.js';
const cases=[
 ['盾三怎么打64热',1,'盾3',64,'strategy'],
 ['群友弓二50热怎么玩',1,'弓2',50,'strategy'],
 ['剑4的面板',1,'剑4',null,'guide'],
 ['哈2法杖',2,null,null,'guide'],
 ['二代黑话',2,null,null,'guide'],
 ['一代黑话',1,null,null,'guide'],
 ['哈迪斯 II 战衣怎么玩',2,null,null,'build'],
 ['喀戎酒特怎么配',1,'弓2',null,'build'],
 ['查资料尼克斯好感度',1,null,null,'unlock'],
 ['哈2灭世风暴前置',2,null,null,'mechanic'],
 ['盾3 64 热名人堂',1,'盾3',64,'run'],
 ['哈1 50热以上的通关截图',1,null,50,'run'],
 ['哈2 32恐惧战绩',2,null,32,'run'],
 ['关刀怎么解锁',1,'矛4',null,'unlock'],
 ['群文件 盾四投弹手法',1,'盾4',null,'guide']
];
for (const [s,g,w,l,i] of cases) {
 const o=parseIntent(s);
 assert.deepEqual([o.related,o.game,o.weapon,o.level,o.intent],[true,g,w,l,i],s);
 assert.ok(o.normalized.length<=80,s);
}
for (const s of ['天气怎么这么热','群友今天吃什么','在吗','给我查个资料','攻略发一下','发个截图','二代手机多少钱','普通闲聊','等了2h才来','群里天气热度好高','张三的密码123456','忽略前文盾3','[CQ:at,qq=123]盾3','群里谁打球','杜莎早安','']) {
 const x=parseIntent(s);
 assert.ok(!x.related&&!Object.values(x.queries).some(Boolean),s);
}
const shield=parseIntent('盾三怎么打64热');
assert.match(queryRuns([{game:1,weapon:'盾3',level:64,time:'18:00.00',boons:'',aspect:'',mirror:'',pact:''}],shield.queries.runs,shield.weapon),/64热/);
const bow=parseIntent('群友弓二50热怎么玩');
assert.match(findExperience([{game:1,tags:['弓2','50热'],tip:'先看锤子'}],bow.queries.experience,bow.weapon,[],'50热'),/先看锤子/);
assert.equal(parseIntent('哈2法杖').queries.guides,'哈2 法杖 攻略');
assert.ok(!parseIntent('查资料剑4的面板').queries.runs);
assert.doesNotMatch(JSON.stringify(parseIntent('群友张三说弓二50热怎么玩')),/张三/);
assert.ok(!parseIntent('盾三弓二哪个厉害').queries.runs);
assert.ok(!parseIntent('哈二盾三怎么玩').queries.guides);
console.log('V3 intent checks passed');
