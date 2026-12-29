import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {companionAnswer} from './v312-companion.js';
import {evaluate} from './v3-quality.js';

const original='怎么解锁打哈迪斯使用伴偶';
test('V312 distinguishes the house permission from merely owning two companions',()=>{
 for(const question of [original,'打哈迪斯为什么用不了伴偶？','一代怎么才能在最终战用伴偶',
  '哈1爹战为什么不能召唤玩偶','Hades I 打老爹能用同伴吗','打冥王怎么解锁伴偶',
  '老爹战的伴偶授权需要几个？','打哈迪斯能用沙迪吗','最终BOSS莫特放不出来怎么办',
  '伴偶菲迪打老爹无法使用','打爹用伴偶怎么解锁','一代打 Hades 的时候怎么召唤巴蒂']){
  const hit=companionAnswer(question);
  assert.ok(hit,question);
  assert.equal(hit.intent,'unlock');
  assert.equal(hit.evidence.game,1);
  assert.equal(hit.evidence.chars,hit.answer.length);
  for(const detail of [/沙迪.*瑞博无需授权/,/第 4 次/,/至少拿到 2 只/,/至少 1 只.*墨纪拉.*塔纳托斯.*杜莎.*阿喀琉斯/,/已获授权/])
   assert.match(hit.answer,detail);
  const v=evaluate({question,source:'kb',...hit});
  assert.ok(v.score>=85&&!v.fatal&&!v.retry,question+' '+v.issues);
 }
});
test('V312 leaves acquisition, builds, unrelated fights and Hades II to other handlers',()=>{
 for(const q of [null,'哈迪斯怎么解锁伴偶','请问伴偶菲迪怎么解锁','墨纪拉好感怎么解锁','怎么获得打老爹用的伴偶',
  '哈迪斯一代怎么玩偶','打老爹用哪个伴偶最好','打哈迪斯伴偶能用几次','老爹战怎么召唤雅典娜',
  '哈2最终战怎么召唤伴偶','哈迪斯Ⅱ打哈迪斯怎么解锁伴偶','一代与二代最终战能用伴偶吗',
  '二代为什么不能使用魔宠','打复仇三姐妹为什么不能用伴偶','伴偶的使用方法','打哈迪斯怎么用求援']){
  assert.equal(companionAnswer(q),null,q??'non-text');
 }
});

const raw=new URL('../../hades-kb/raw/',import.meta.url);
test('V312 checks the actual permission event, gift counts, trait blocks and Chinese labels',
 {skip:!fs.existsSync(new URL('hades1/Scripts/NPCData.lua',raw))},()=>{
 const files=new Map();
 for(const source of companionAnswer(original).evidence.sources){
  const [name,range]=source.split(':');
  const [start,end]=range.split('-').map(Number);
  const text=fs.readFileSync(new URL(name,raw),'utf8').split(/\r?\n/).slice(start-1,end);
  assert.equal(text.length,end-start+1);
  const key=name.split('/').at(-1);
  files.set(key,(files.get(key)||'')+'\n'+text.join('\n'));
 }
 const npc=files.get('NPCData.lua');
 assert.match(npc,/HadesAllowsLegendaryKeepsakes01\s*=[\s\S]*?RequiredTextLines = \{ "HadesGift04" \}/);
 const events=['MegaeraGift07','ThanatosGift07_A','DusaGift07','AchillesGift07_A','SkellyGift07','SisyphusGift07_A'];
 const names=line=>[...line.matchAll(/"(\w+Gift07(?:_A)?)"/g)].map(m=>m[1]).sort();
 assert.deepEqual(names(npc.match(/RequiredAnyTextLines = .*/)[0]),events.slice(0,4).sort());
 const min=npc.match(/RequiredMinAnyTextLines = .*/)[0];
 assert.deepEqual(names(min),[...events].sort());
 assert.match(min,/Count = 2/);
 assert.match(files.get('RoomEvents.lua'),/TextLinesRecord\["HadesAllowsLegendaryKeepsakes01"\] ~= nil then\s*eventSource.BlockHadesAssistTraits = false\s*else\s*eventSource.BlockHadesAssistTraits = true/);
 const traits=files.get('TraitData.lua'),gift=files.get('GiftData.lua'),zh=files.get('HelpText.zh-CN.sjson');
 assert.match(zh,/已获授权[\s\S]*可在对战哈迪斯时召唤/);
 const blocks=traits.split(/\n(?=\t\w+AssistTrait =)/);
 for(const [id,label] of Object.entries({Fury:'巴蒂',Thanatos:'莫特',Dusa:'菲迪',AchillesPatroclus:'安托斯',Skelly:'瑞博',Sisyphus:'沙迪'})){
  const trait=id+'AssistTrait';
  assert.ok(gift.includes('[7] = { Gift = "'+trait+'", RequiredResource = "SuperGiftPoints"'));
  assert.ok(zh.split('Id = "'+trait+'"')[1].split('\n')[1].includes(label));
  const block=blocks.find(b=>b.startsWith('\t'+trait+' ='));
  assert.equal(block.includes('CurrentRoomValueFalse = "BlockHadesAssistTraits"'),!['Skelly','Sisyphus'].includes(id),trait);
 }
});
