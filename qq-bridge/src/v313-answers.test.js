import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {targetedAnswer} from './v313-answers.js';
import {evaluate} from './v3-quality.js';

function checked(question){
 const hit=targetedAnswer(question);
 assert.ok(hit?.answer,question);
 assert.equal(hit.evidence.game,1);
 assert.equal(hit.evidence.grounded,true);
 assert.equal(hit.evidence.retrieval,'targeted');
 assert.equal(hit.evidence.chars,hit.answer.length);
 const v=evaluate({question,source:'kb',...hit});
 assert.ok(v.score>=85&&!v.fatal&&!v.retry,question+' '+v.issues);
 return hit.answer;
}
test('V313 Hades heart lock is his post-ending conversation, not the Zeus bond',()=>{
 for(const q of ['如何解锁与 hades 的好感度','如何解锁与哈迪斯的好感度锁','哈迪斯本人心锁怎么开','一代老爹第二颗爱心怎么解锁','冥王送不了第二瓶蜜露怎么办']){
  const a=checked(q);
  assert.match(a,/哈迪斯.*蜜露.*主线结局.*珀尔塞福涅/);
  assert.match(a,/至少 2 轮.*回家.*王后.*心锁.*死者印记/);
  assert.doesNotMatch(a,/宙斯|雷神/);
 }
});
test('V313 Ares dash reports single-hit damage separately from projectile timing',()=>{
 for(const q of ['请告诉我利刃冲刺的攻击间隔和持续时间','战冲的数值','一代战冲的数值','战神冲刺多久触发一次？','哈1阿瑞斯的冲刺每跳伤害多少']){
  const a=checked(q);
  assert.match(a,/冲刺起点/);
  assert.match(a,/普通 10、稀有 12、史诗 14、英雄 16/);
  assert.match(a,/基础攻击间隔 0\.2 秒，持续 1 秒/);
  assert.doesNotMatch(a,/固定.*5次|必定.*5次|每击 6 点/);
 }
 assert.match(checked('如何使用战神冲刺'),/斜向冲开.*脚下/);
});
test('V313 Pom additions are independently rounded and do not scale with rarity',()=>{
 for(const q of ['请告诉我3级史诗利刃冲刺的面板','战冲史诗三级伤害多少','哈一战神冲刺史诗lv.3面板']){
  assert.match(checked(q),/史诗3级面板每击 24 点.*14 \+ 6 \+ 4 = 24/);
 }
 assert.match(checked('普通3级战冲面板'),/每击 20 点/);
 assert.match(checked('英雄4级战冲面板'),/每击 29 点/);
 assert.match(targetedAnswer('战冲99级面板').gap,/未核实/);
});
test('V313 respects edition, other characters, combinations and comparisons',()=>{
 for(const q of [null,'哈迪斯宙斯好感度怎么解锁','如何解锁与宙斯的好感度','哈迪斯一代怎么解锁墨纪拉的心锁','哈迪斯打伴偶怎么解锁','哈迪斯II 心锁',
  '二代战冲的数值','哈迪斯2阿瑞斯冲刺数值','一代和二代战冲面板','战冲和神圣冲刺的伤害','利刃冲刺双重前置','利刃冲刺打满总伤害','实战冲刺要多久','战冲冷却多久','战冲的旧版数据']){
  assert.equal(targetedAnswer(q),null,q??'non-text');
 }
});

const raw=new URL('../../hades-kb/raw/',import.meta.url);
test('V313 source ranges still support the answer for this game snapshot',
 {skip:!fs.existsSync(new URL('hades1/Scripts/TraitData.lua',raw))},()=>{
 const sources=new Map();
 for(const q of ['战冲的数值','如何解锁与哈迪斯的好感度锁']){
  for(const src of targetedAnswer(q).evidence.sources){
   const [file,range]=src.split(':');
   const [a,b]=range.split('-').map(Number);
   const lines=fs.readFileSync(new URL(file,raw),'utf8').split(/\r?\n/).slice(a-1,b);
   assert.equal(lines.length,b-a+1);
   const name=file.split('/').at(-1);
   sources.set(name,(sources.get(name)||'')+'\n'+lines.join('\n'));
  }
 }
 assert.match(sources.get('PlayerProjectiles.sjson'),/AresRushProjectile.*MultiDetonate = true\s+TotalFuse = 1\.0\s+Fuse = 0\.2/s);
 const trait=sources.get('TraitData.lua');
 assert.match(trait,/DuplicateStrongMultiplier = -0\.40.*DefaultDiminishingReturnsMultiplier = 0\.7/s);
 assert.match(trait,/AresRushTrait.*Multiplier = 1\.0,.*Multiplier = 1\.2,.*Multiplier = 1\.4,.*Multiplier = 1\.6,.*AresRushProjectile.*BaseMin = 10,.*BaseMax = 10,.*AsInt = true,.*MinMultiplier = 0\.2,.*Value = DuplicateStrongMultiplier/s);
 assert.match(trait,/AresDragTrait.*AresRushTrait.*TotalFuse/s);
 assert.match(sources.get('UpgradeChoice.lua'),/StackOnly.*AddTraitToHero\(\{ TraitName = upgradeData\.Name\s*\}\)/s);
 assert.match(sources.get('TraitScripts.lua'),/RarityMultiplier or 1.*ChangeType = "Add".*numExisting - 1.*value \* totalMultiplier.*round\(value\)/s);
 assert.match(sources.get('UtilityScripts.lua'),/math\.floor\(num \* mult \+ 0\.5\)/);
 assert.match(sources.get('GiftData.lua'),/NPC_Hades_01.*Locked = 2.*HadesShoutKeepsake.*HadesPostEnding02/s);
 assert.match(sources.get('NPCData.lua'),/HadesPostEnding02.*Ending01.*PersephoneHomeMeeting01.*HadesGift01.*HadesGift01_B.*MinRunsSinceAnyTextLines.*Count = 2/s);
 assert.match(sources.get('RunManager.lua'),/runsSinceOccurred < requirements.MinRunsSinceAnyTextLines.Count/);
});
