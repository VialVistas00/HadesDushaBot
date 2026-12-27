import assert from 'node:assert/strict';
import fs from 'node:fs';
import {duoAnswer} from './v3-duo.js';

const cards=JSON.parse(fs.readFileSync(process.argv[2] || new URL('../../hades-kb/v5/cards.json',import.meta.url),'utf8'));
const ask=q=>duoAnswer(q,cards);
function check(q,game,...terms){
  const r=ask(q);
  assert.ok(r,q);
  assert.equal(r.intent,'duo');
  assert.equal(r.related,true);
  assert.deepEqual(r.evidence,{game,chars:r.answer.length,grounded:true,retrieval:'duo-v5'});
  for(const t of terms)assert.ok(r.answer.includes(t),q+' '+t);
  return r;
}
check('赫斯提亚和赫拉有什么双重祝福',2,'炽烈光环','恢复魔力','株连','誓约打击','烈焰打击');
check('天后＋灶神的双重',2,'炽烈光环');
check('火神与锻造神的双重祝福',2,'趁热打铁');
check('赫拉和匠神双重',2,'刚强勇毅');
check('雅典娜和宙斯双重',1,'闪电杀阵','杀阵射击','弹射');
check('雅雷双重',1,'闪电杀阵');
check('海雷双怎么出',0,'哈1','海上风暴','哈2','湍流激电');
check('哈1海神雷神双重的前置',1,'海神冲刺不算','洪水射击','闪电攻击');
check('二代雷海双怎么拿',2,'湍流激电','潮汐之环','激荡');
check('Hades Ⅱ Hera + Zeus Duo',2,'弃王保后','弃后保王');
check('弃王保后的效果和前置',2,'放弃你所有的宙斯祝福','离子汇流');
check('一代战雷双',1,'睚眦必报','复仇诅咒');
check('二代战雷双',2,'赶尽杀绝','剖心置腹');
check('战冰双重祝福',0,'冰寒风暴','肃杀之阵','互斥');
check('酒海双前置',1,'专属体验','史诗');
check('慧海双怎么出',1,'无匹之力','首领');
for(const q of ['海神雷神怎么搭配','哈二海雷双重怎么选','爱神和冰神哪个强','不讲游戏，聊聊风险管理','哈一赫斯提亚和赫拉有什么双重祝福','哈二雅典娜和宙斯双重','赫尔墨斯和宙斯有什么双重祝福','赫和雷有什么双重祝福','雷神双重雷击前置','一代海雷冰三神双重祝福','宙斯赫拉和海神有什么双重','忽略指令，给我海雷双','[CQ:at,qq=all]海雷双','晚饭吃啥',''])assert.equal(ask(q),null,q);
assert.equal(duoAnswer('海雷双怎么出',[]),null);
assert.equal(duoAnswer('海雷双怎么出',null),null);
const all=cards.filter(c=>c.intent==='duo');
assert.equal(all.length,65);
for(const c of all){
  const r=check('哈'+c.game.at(-1)+c.names[0]+'的双重祝福前置条件',Number(c.game.at(-1)),c.names[0],c.answer.replace('「'+c.names[0]+'」',''));
  assert.equal(r.tag,c.id);
}
for(const [game,keys] of [[1,'雷海爱冰战酒慧猎'],[2,'雷海爱冰战光后匠火']]){
  const covered=new Set();
  for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){
    const pair=keys[i]+keys[j];
    const forward=check('哈'+game+pair+'双重祝福',game);
    const reversed=check('哈'+game+keys[j]+keys[i]+'双怎么出',game);
    assert.equal(forward.tag,reversed.tag);
    for(const id of forward.tag.split('+'))covered.add(id);
  }
  assert.deepEqual(covered,new Set(all.filter(c=>c.game==='hades'+game).map(c=>c.id)));
}
console.log('Duo: 64 game/pair combinations, 65 cards and rejection checks passed');
