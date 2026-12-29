import test from 'node:test';
import assert from 'node:assert/strict';
import {createReviewer} from './v3-review.js';

function conversation(t){
 let mid=0,now=1000;
 const guide='群攻略 · 哈2 · 图鉴（旧版本，仅供参考）\n室内温度 祝福前置\n旧版图鉴中「室内温度」的前置条件为火山打击、火山绝技、锤击奔行中任选一项，并且冰霜打击、冰霜绝技中任选一项。';
 const proof={exact:q=>{
  const tag=['炽烈光环','碎冰重击'].find(n=>q.includes(n));
  if(!tag)return null;
  const answer='【二代】「'+tag+'」每组至少拿一个：第一组选主神打击，第二组选另一主神绝技。满足后才有机会出现。';
  return {tag,intent:'duo',answer,related:true,evidence:{grounded:true,game:2,intent:'duo',chars:answer.length}};
 }};
 const engine=createReviewer({group:42,schedule:false,proof,clock:()=>now,videoLookup:()=>null,
  ledger:{record(){},feedback(){},preference(){return null}},lookup:route=>route==='guides'?guide:null,
  ask:async()=>({related:false})});
 t.after(()=>engine.close());
 async function turn(question,user=11,ok=true){
  const event={group_id:42,user_id:user,self_id:1,message_id:++mid,message:[
   {type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let answer='';
  await engine.reply({question,event,send:async s=>{answer=s;return {ok}}});
  return answer;
 }
 return {turn,expire(){now+=180001}};
}

test('an archived miss can switch to current requirements and back without borrowing evidence',async t=>{
 const {turn}=conversation(t);
 assert.match(await turn('查群文件 哈二旧版炽烈光环的前置'),/没有找到/);
 assert.match(await turn('那现在呢？'),/炽烈光环.*每组至少/);
 assert.match(await turn('再查旧版'),/旧版.*没有找到.*炽烈光环/);
 assert.match(await turn('查新版'),/炽烈光环.*每组至少/);
});
test('an original archived name survives a god-pair crosswalk',async t=>{
 const {turn}=conversation(t);
 assert.match(await turn('查群文件 哈二旧版室内温度的前置'),/锤击奔行/);
 const current=await turn('正式版呢');
 assert.match(current,/碎冰重击.*不能据此认定为同效果改名/);
 assert.doesNotMatch(current,/锤击奔行/);
 assert.match(await turn('那旧版呢'),/锤击奔行/);
});
test('version-only questions do not borrow another user, failed delivery or expired context',async t=>{
 const {turn,expire}=conversation(t);
 const q='哈二碎冰重击双重祝福前置是什么';
 await turn(q,12,false);
 assert.doesNotMatch(await turn('旧版呢',12),/碎冰重击/);
 await turn(q,13);
 assert.doesNotMatch(await turn('旧版呢',14),/碎冰重击/);
 assert.match(await turn('旧版呢',13),/没有找到.*碎冰重击/);
 expire();
 assert.doesNotMatch(await turn('现在呢',13),/碎冰重击/);
});
test('source follow-ups refer to the last version and never assert evidence for gaps',async t=>{
 const {turn}=conversation(t);
 await turn('查群文件 哈二旧版炽烈光环的前置');
 const missing=await turn('出处呢');
 assert.match(missing,/旧版.*炽烈光环.*没有|没有.*旧版.*炽烈光环/);
 assert.doesNotMatch(missing,/Lua|lua|灭世风暴/);
 await turn('那现在呢');
 assert.match(await turn('出处呢'),/二代.*现行.*炽烈光环/);
 await turn('查群文件 哈二旧版室内温度的前置',19);
 assert.match(await turn('出处呢',19),/旧版.*室内温度/);
 await turn('那现在呢',19);
 assert.match(await turn('出处呢',19),/室内温度.*碎冰重击.*神祇组合/);
 await turn('那旧版呢',19);
 assert.doesNotMatch(await turn('出处呢',19),/碎冰重击|TraitData/);
});
import {createEvidence} from './v3-evidence.js';
test('card metadata without a script snapshot cannot assert numeric line ranges',()=>{
 const name='碎冰重击';
 function evidence(sources){
  return createEvidence([{game:'hades2',intent:'duo',names:[name],sources,
   answer:'「碎冰重击」每组至少拿一个。'}]).exact('哈2碎冰重击双重祝福前置是什么').evidence;
 }
 const unrelated=['D:/private/TraitData.lua:1-3','hades2/Scripts/TraitData_Duo.lua:632-671',
  'hades1/Scripts/TraitData.lua:1-5','hades2/Scripts/TraitData.lua:518-511'];
 assert.equal(evidence(unrelated).gateLines,undefined);
 const hit=evidence([...unrelated,'hades2/Scripts/TraitData.lua:511-518']);
 assert.equal(hit.gateLines,undefined);
 assert.doesNotMatch(JSON.stringify(hit),/private|Scripts|632/);
});
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {loadEvidence} from './v3-evidence.js';
test('loaded duo citations relocate unchanged definitions and suppress mismatched groups',async t=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'duo-ref-'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
 const dir=path.join(root,'v5'),scripts=path.join(root,'raw/hades2/Scripts');
 for(const d of [dir,scripts])fs.mkdirSync(d,{recursive:true});
 const lua=path.join(scripts,'TraitData.lua');
 const source=['LinkedTraitData =','{','Fire = { "Burn", }, -- "Unused",','}',
  'TraitRequirements =','{','ClearRootBoon =','{','OneFromEachSet =','{',
  'LinkedTraitData.Fire,','{ "Cold" },','},','},','}'];
 const effects=['烈焰打击','冰霜打击'].map((name,i)=>({game:'hades2',intent:'effect',id:i?'Cold':'Burn',
  names:[name],answer:'测试效果',sources:['local']}));
 const card={game:'hades2',intent:'duo',id:'ClearRootBoon',names:['碎冰重击'],answer:'「碎冰重击」每组至少拿一个。',
  sources:['hades2/Scripts/TraitData.lua:7-14'],groups:[['烈焰打击'],['冰霜打击']]};
 fs.writeFileSync(path.join(dir,'cards.json'),JSON.stringify([...effects,card]));
 fs.writeFileSync(path.join(dir,'dynamic_audit.json'),'[]');
 const original=fs.readFileSync;
 let luaReads=0,cardReads=0,replaceDuringRead=false;
 const spy=t.mock.method(fs,'readFileSync',function(file,...args){
  const data=original.call(this,file,...args);
  if(file===path.join(dir,'cards.json'))cardReads++;
  if(file===lua){
   luaReads++;
   if(replaceDuringRead){
    replaceDuringRead=false;
    fs.writeFileSync(lua,'-- updating\n');
   }
  }
  return data;
 });
 const resident=loadEvidence(dir);
 const ask=()=>resident.exact('哈2碎冰重击双重祝福前置是什么');
 assert.ok(ask().answer);
 const full=source.join('\n');
 fs.writeFileSync(lua,full);
 assert.deepEqual(ask().evidence?.gateLines,[7,14]);
 for(let i=0;i<10;i++)assert.ok(ask().answer);
 assert.equal(luaReads,1);
 fs.writeFileSync(lua,'-- shifted\n'+full);
 assert.deepEqual(ask().evidence?.gateLines,[8,15]);
 fs.writeFileSync(lua,full.replace('"Cold"','"Burn"'));
 assert.ok(resident.exact('哈2匠冰双重祝福').gateConflict);
 assert.ok(ask().gateConflict);
 fs.renameSync(lua,lua+'.offline');
 assert.ok(ask().gateConflict);
 fs.writeFileSync(lua,full);
 replaceDuringRead=true;
 assert.ok(ask().gateConflict);
 assert.ok(ask().gateConflict);
 fs.writeFileSync(lua,full);
 assert.deepEqual(ask().evidence?.gateLines,[7,14]);
 assert.equal(cardReads,1);
 assert.equal(luaReads,6);
 spy.mock.restore();
 fs.renameSync(lua,lua+'.saved');
 const cite=()=>loadEvidence(dir).exact('哈2碎冰重击双重祝福前置是什么')?.evidence?.gateLines;
 assert.equal(cite(),undefined);
 assert.ok(loadEvidence(dir).exact('哈2碎冰重击双重祝福前置是什么').answer.includes('每组至少'));
 fs.writeFileSync(lua,source.join('\n'));
 assert.deepEqual(cite(),[7,14]);
 for(const ref of ['hades1/Scripts/TraitData.lua:7-14','hades2/Scripts/TraitData_Duo.lua:7-14',
                   'D:/private/TraitData.lua:7-14','hades2/Scripts/TraitData.lua:14-7']){
  fs.writeFileSync(path.join(dir,'cards.json'),JSON.stringify([...effects,{...card,sources:[ref]}]));
  assert.equal(cite(),undefined,ref);
 }
 fs.writeFileSync(path.join(dir,'cards.json'),JSON.stringify([...effects,card]));
 fs.writeFileSync(lua,'\n'+source.join('\n'));
 assert.deepEqual(cite(),[8,15]);
 fs.writeFileSync(lua,source.join('\n').replace('OneFromEachSet =','-- blank\nOneFromEachSet ='));
 assert.deepEqual(cite(),[7,15]);
 for(const change of [s=>s.replace('ClearRootBoon','Other'),s=>s.replace('OneFromEachSet','OneOf'),
   s=>s.replace('"Cold"','"Burn"'),s=>s.replace('"Burn"','"Unused"'),s=>s.replace('ClearRootBoon','--ClearRootBoon')]){
  fs.writeFileSync(lua,change(source.join('\n')));
  assert.equal(cite(),undefined);
  const proof=loadEvidence(dir);
  for(const q of ['哈2碎冰重击双重祝福前置是什么','哈2匠冰双重祝福']){
   const result=proof.exact(q);
   assert.equal(result?.answer,undefined,q);
   assert.match(result?.gap,/前置.*复核/,q);
  }
 }
 const guide='群攻略 · 哈2 · 早期体验版（旧版本，仅供参考）\n室内温度 祝福前置\n旧版图鉴中「室内温度」的前置条件为火山打击、火山绝技、锤击奔行中任选一项，并且冰霜打击、冰霜绝技中任选一项。';
 let requests=0,id=0;
 const engine=createReviewer({group:42,proof:loadEvidence(dir),schedule:false,videoLookup:()=>null,
   ledger:{record(){},preference(){return null}},lookup:route=>route==='guides'?guide:null,
   ask:async()=>{requests++;return {related:true,answer:card.answer}}});
 t.after(()=>engine.close());
 async function turn(question){
  const event={group_id:42,user_id:23,self_id:1,message_id:++id,
   message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let answer='';
  await engine.reply({event,question,initial:guide,send:async s=>{answer=s;return {ok:true}}});
  return answer;
 }
 assert.match(await turn('哈二旧版室内温度的前置'),/锤击奔行/);
 assert.match(await turn('那现在呢'),/碎冰重击.*未通过.*复核/);
 assert.match(await turn('再查旧版'),/锤击奔行/);
 fs.writeFileSync(lua,full);
 assert.match(await turn('那现在呢'),/每组至少/);
 fs.writeFileSync(lua,'-- updated\n'+full);
 assert.match(await turn('出处呢'),/第 8 至 15 行/);
 fs.writeFileSync(lua,full.replace('"Cold"','"Burn"'));
 const warning=await turn('出处呢');
 assert.match(warning,/重新复核|重新核对/);
 assert.doesNotMatch(warning,/第 .*行|每组至少/);
 assert.equal(requests,0);
});
test('resident evidence reloads only a complete audited pair and never revives retired Lua checks',t=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'duo-live-'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
 const dir=path.join(root,'v5'),scripts=path.join(root,'raw/hades2/Scripts');
 for(const d of [dir,scripts])fs.mkdirSync(d,{recursive:true});
 const lua=path.join(scripts,'TraitData.lua');
 const write=(file,value)=>fs.writeFileSync(path.join(dir,file),JSON.stringify(value));
 const source=['LinkedTraitData =','{','Fire = { "Burn", },','}',
  'TraitRequirements =','{','ClearRootBoon =','{','OneFromEachSet =','{',
  'LinkedTraitData.Fire,','{ "Cold" },','},','},','}'].join('\n');
 const effects=['烈焰打击','冰霜打击','冰霜绝技'].map((name,i)=>({game:'hades2',intent:'effect',id:['Burn','Cold','Frost'][i],
  names:[name],answer:'测试效果',sources:['local']}));
 const cards=name=>[...effects,{game:'hades2',intent:'duo',id:'ClearRootBoon',names:['碎冰重击'],
  answer:'「碎冰重击」每组至少拿一个。烈焰打击和'+name,sources:['hades2/Scripts/TraitData.lua:7-14'],groups:[['烈焰打击'],[name]]}];
 const install=name=>write('cards.json',cards(name));
 install('冰霜打击');
 write('dynamic_audit.json',[]);
 fs.writeFileSync(lua,source);
 const resident=loadEvidence(dir);
 const hit=()=>resident.exact('哈2碎冰重击双重祝福前置是什么');
 assert.match(hit().answer,/冰霜打击/);
 fs.writeFileSync(lua,source.replace('"Cold"','"Frost"'));
 assert.ok(hit().gateConflict);
 install('冰霜绝技');
 assert.equal(hit().answer,undefined);
 write('dynamic_audit.json',[{status:'reviewed',name:'碎冰重击'}]);
 assert.match(hit().answer,/冰霜绝技/);
 fs.writeFileSync(path.join(dir,'cards.json'),'{');
 assert.equal(hit().answer,undefined);
 fs.renameSync(lua,lua+'.offline');
 write('dynamic_audit.json',[]);
 install('冰霜打击');
 assert.equal(hit().answer,undefined);
 fs.renameSync(lua+'.offline',lua);
 assert.ok(hit().gateConflict);
 write('dynamic_audit.json',[{status:'deferred',name:'碎冰重击'}]);
 install('冰霜绝技');
 assert.ok(!hit()?.answer);
 assert.ok(!resident.exact('哈2匠冰双重祝福')?.answer);
});
import {createHash} from 'node:crypto';
test('a generation marker binds both files on startup, update and recovery',t=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-generation-'));
 t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
 function write(file,value){
  const data=JSON.stringify(value);
  fs.writeFileSync(path.join(dir,file),data);
  return createHash('sha256').update(data).digest('hex');
 }
 const marker='evidence-generation.json';
 const card={game:'hades2',intent:'duo',id:'ClearRootBoon',names:['碎冰重击'],sources:['local']};
 const manifest={'cards.json':write('cards.json',[{...card,answer:'第一版'}]),'dynamic_audit.json':write('dynamic_audit.json',[])};
 write(marker,{});
 const proof=loadEvidence(dir);
 const query=()=>proof.exact('哈2碎冰重击双重祝福前置是什么');
 assert.ok(query().gap);
 write(marker,manifest);
 assert.match(query().answer,/第一版/);
 manifest['cards.json']=write('cards.json',[{...card,answer:'第二版'}]);
 assert.ok(query().gap);
 manifest['dynamic_audit.json']=write('dynamic_audit.json',[{name:'碎冰重击',status:'reviewed'}]);
 assert.ok(query().gap);
 write(marker,manifest);
 assert.match(query().answer,/第二版/);
 fs.renameSync(path.join(dir,marker),path.join(dir,'old'));
 assert.ok(query().gap);
 write(marker,manifest);
 assert.match(query().answer,/第二版/);
});
test('a deferred duo blocks aliases, deity pairs, old previews and fallback services',async t=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'duo-deferred-'));
 t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
 const card={game:'hades2',intent:'duo',id:'ClearRootBoon',names:['碎冰重击','碎冰别名'],
  answer:'「碎冰重击」每组至少拿一个。旧条件不可展示。',sources:['local']};
 const write=(file,value)=>fs.writeFileSync(path.join(dir,file),JSON.stringify(value));
 const install=audit=>{
  write('cards.json',[card,{...card,game:'hades1',id:'Other',intent:'effect',answer:'同名一代效果。'}]);
  write('dynamic_audit.json',audit);
 };
 install([]);
 const proof=loadEvidence(dir);
 let id=0,requests=0;
 const engine=createReviewer({group:42,schedule:false,proof,
   ledger:{record(){},feedback(){},preference(){return null}},lookup:()=>null,
   ask:async()=>{requests++;return {related:true,answer:card.answer}}});
 t.after(()=>engine.close());
 async function turn(question,user){
  const event={group_id:42,self_id:1,user_id:user,message_id:++id,message:[
   {type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let answer='';
  await engine.reply({event,question,initial:'群攻略 · 哈2 · 过期前置记录。旧条件不可展示。',
    send:async text=>{answer=text;return {ok:true}}});
  return answer;
 }
 const name='哈二碎冰重击前置是什么';
 assert.match(await turn(name,20),/每组至少/);
 install([{game:'hades2',id:card.id,name:'碎冰重击',status:'deferred'},
          {game:'hades2',name:'警觉',status:'deferred'}]);
 assert.equal(proof.hold('哈二打怪要保持警觉吗'),null);
 assert.equal(proof.hold('哈二提高警觉有帮助吗'),null);
 assert.ok(proof.hold('哈二警觉有什么效果')?.deferred);
 assert.match(await turn('出处呢',20),/重新核对|待复核/);
 for(const [i,q] of [name,'哈二碎冰别名的前置','哈2匠冰双重祝福','哈2室内温度怎么出','哈二碎冰重击视频笔记前置'].entries()){
  const answer=await turn(q,30+i);
  assert.match(answer,/待复核/,q);
  assert.doesNotMatch(answer,/旧条件|每组至少/);
 }
 assert.equal(requests,0);
 assert.match(proof.exact('哈一碎冰重击有什么效果')?.answer,/同名一代效果/);
 install([]);
 assert.match(proof.exact(name).answer,/每组至少/);
});
test('removed duo retains a name-only hold across repeated updates and by ID after restart',t=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'duo-removed-'));
 t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
 const base={game:'hades2',sources:['fixture'],intent:'effect',answer:'可用的无关效果。'};
 const original={...base,id:'ClearRootBoon',intent:'duo',names:['碎冰重击','冰匠别名'],answer:'旧版不可引用。'};
 const safe={...base,id:'DifferentTrait',names:['碎冰重击','独立效果']};
 const blocked={game:'hades2',id:'ClearRootBoon',name:'碎冰重击',status:'deferred'};
 function install(cards,audit){
  fs.writeFileSync(path.join(dir,'cards.json'),JSON.stringify(cards));
  fs.writeFileSync(path.join(dir,'dynamic_audit.json'),JSON.stringify(audit));
 }
 install([original,safe],[]);
 const live=loadEvidence(dir);
 for(let n=0;n<2;n++){
  install([safe],[blocked]);
  for(const q of ['哈二冰匠别名的前置','碎冰重击怎么出','哈二匠冰双重祝福','冰匠双重','哈二匠冰前置']){
   assert.ok(live.exact(q)?.deferred,q);
  }
  assert.match(live.exact('哈二独立效果有什么效果')?.answer,/可用/);
 }
 const restart=loadEvidence(dir);
 assert.ok(restart.exact('哈2赫菲斯托斯和得墨忒耳双重祝福')?.deferred);
 install([safe],[{...blocked,aliases:['冰匠别名']}]);
 const cold=loadEvidence(dir);
 assert.ok(cold.exact('冰匠别名前置')?.deferred);
 assert.match(cold.exact('哈二独立效果有什么效果')?.answer,/可用/);
 assert.equal(cold.hold('哈一匠冰双重'),null);
 install([original,safe],[]);
 assert.match(live.exact('哈二冰匠别名前置')?.answer,/旧版不可引用/);
});
