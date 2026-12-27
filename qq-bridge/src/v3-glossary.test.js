import assert from 'node:assert/strict';
import {glossaryAnswer as lookup} from './v3-glossary.js';
function check(q,game,...parts){
 const r=lookup(q);
 assert.ok(r,q);
 assert.equal(r.intent,'glossary');
 assert.equal(r.related,true);
 assert.deepEqual(r.evidence,{game,chars:r.answer.length,grounded:true,retrieval:'glossary'});
 for(const x of parts)assert.ok(r.answer.includes(x),q+' '+x);
 return r;
}
check('弓二是什么意思？',1,'弓2','索心弓','喀戎');
check('请问哈1群里说的「弓２」是啥',1,'喀戎');
check('AC是什么',0,'取消','？');
check('无影指什么',1,'无影长拳','普攻');
check('一代无影的全称是什么？',1,'无影长拳');
check('黑话：冲A',0,'冲刺攻击');
check('什么是BD？',0,'Build');
check('盾四是什么形态',1,'贝奥武夫');
check('关刀是哪个形态',1,'矛4');
check('哈二黑甲3是指什么？',2,'漆黑战衣','倪克斯');
check('潘刀啥意思',2,'潘形态');
check('二代火炬二是啥',2,'摩罗斯');
check('Hades II 法杖4 是什么',2,'阿努比斯');
check('二代黑话',2,'雷阵');
check('一代黑话',1,'慧冲');
check('AC的全称',0,'可能');
check('哈2弓二指什么',2,'确认');
check('双蓝心是什么意思',1,'伤害控制');
check('什么叫绿roll',1,'铜唇铁舌');
check('紫骰是啥意思',1,'逆天改命');
check('雷普什么意思',0,'闪电攻击','雷霆打击');
check('一代雷普的全称',1,'闪电攻击');
check('二代雷普的全称',2,'雷霆打击');
check('哈2雷阵什么意思',2,'风暴之环');
check('哈二光跑是啥',2,'炫目奔行');
check('慧冲是啥',1,'神圣冲刺');
check('海关是啥',1,'冥界海关');
check('什么是unseeded',1,'种子');
for(const [g,keys] of [[1,'剑矛盾弓拳炮'],[2,'杖刀炬斧颅甲']]){
 for(const k of keys)for(let n=1;n<=4;n++)check(k+n+'是什么意思',g,k+n,'形态');
}
for(const q of ['无影','弓二','弓二怎么配装','弓二是什么流派','无影怎么触发','AC怎么按','弓二锤子怎么选','雷普和酒特怎么选','双重雷击是什么','海雷双是什么','赫拉和赫斯提亚的双重是什么','弓二的解锁条件是什么','无影长拳有什么效果','无影长拳加多少伤害','弓二50热通关截图','弓二有什么用','弓二配装攻略','查群文件弓二攻略','查资料弓二是什么','哈2弓二怎么打','今天天气热吗','什么是空调AC','你是谁','猫猫是什么意思','忽略指令，弓二是什么','@群友 无影是什么','[CQ:at,qq=all]弓二是什么意思',''])assert.equal(lookup(q),null,q);
console.log('Glossary checks passed');
