import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {enableVision,secondPanel,reconcile} from './hades-live.js';
import {queryRuns} from './hades-runs.js';
import {modernDuo} from './v31-duos.js';
import {applyBackfill,addIcons,describeImage} from './v31-vision.js';
import {loadGuides} from './hades-guides.js';
import {currentAnswer,digest} from './v31-editions.js';
import {createStudy} from './v31-study.js';
import {createEvidence} from './v3-evidence.js';

function scratch(t){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'v31-test-'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));return root;
}
const sample={game:1,level:60,time:'19:02.01',weapon:'盾3',aspect:'宙斯形态',boons:'神圣冲刺3级',pact:'',mirror:''};
const image={type:'image',data:{url:'https://multimedia.nt.qq.com.cn/download?test=3'}};
const at={type:'at',data:{qq:1}},q={type:'text',data:{text:'识别配置'}};
const event=(message,id=10)=>({group_id:42,user_id:2,self_id:1,message_id:id,message});
const icons={game:1,boons:['神圣冲刺','雷霆乱舞','[CQ:at,qq=all]'],pact:'敌血+30%、极端措施4',mirror:'背刺+50%'};
const h2={game:2,boons:['心动打击','心动绝技'],iconWeapon:'斧4',iconAspect:'涅伽尔形态',arcana:'已用悟性30',mirror:'封镜12'};
const panel={time:'19:22.28',level:17};
const full={game:2,title:'胜利',time:'19:22:28',level:'V'};
test('action panel needs two corroborating reads, rejects conflicts and preserves absent fear',()=>{
 assert.equal(reconcile(full,panel,[]),null);
 assert.equal(secondPanel(full,panel,null,h2,[]),null);
 assert.equal(secondPanel(full,panel,panel,{...h2,fear:18},[]),null);
 assert.equal(secondPanel(full,panel,{...panel,level:22},h2,[]),null);
 assert.equal(secondPanel({...full,title:'失败'},panel,panel,h2,[]),null);
 assert.equal(secondPanel(full,panel,panel,icons,[]),null);
 assert.equal(secondPanel({...full,time:'01:01.00'},panel,null,{...h2,fear:17},[]),null);
 assert.equal(secondPanel(full,panel,null,{...h2,fear:17},[]).level,17);
 assert.equal(secondPanel(full,panel,panel,h2,[]).time,panel.time);
 const missing={...panel,level:null};
 assert.equal(secondPanel(full,missing,missing,h2,[]).level,null);
 assert.equal(secondPanel(full,missing,missing,{...h2,fear:17},[]),null);
});
test('second game uses verified aspect order, never a mirror, and marks guessed fields',()=>{
 const r=secondPanel(full,panel,panel,h2,[]);
 assert.ok(addIcons(r,h2));
 assert.equal(r.weapon,'斧4');assert.equal(r.mirror,'');
 const answer=describeImage(r);
 assert.match(answer,/涅伽尔形态/);assert.match(answer,/悟性30/);
 assert.doesNotMatch(answer,/热度契约|圣镜|封镜/);
 assert.match(queryRuns([r],'哈二斧四 17恐惧截图的悟性','斧4'),/具体卡牌未确认/);
 const blocked={...r,weapon:'',aspect:'墨利诺厄形态'};
 addIcons(blocked,h2);assert.equal(blocked.weapon,'');
 const mismatch={...r,weapon:'',aspect:''};
 addIcons(mismatch,{...h2,iconWeapon:'杖1'});assert.equal(mismatch.weapon,'');
});
test('unique time with missing fear cannot leak into a numbered run',t=>{
 const root=scratch(t),row={...sample,weapon:'',aspect:'',game:2,level:null};
 const another={...row,level:0};
 fs.writeFileSync(path.join(root,'arm-backfill.json'),JSON.stringify([{...row,...h2,mirror:''}]));
 assert.equal(applyBackfill(root,[row,another]).weapon,1);
 assert.equal(row.weapon,'斧4');assert.equal(another.weapon,'');
 assert.doesNotMatch(queryRuns([row,another],'哈2斧四 0恐惧截图','斧4'),/涅伽尔/);
});
test('partial H2 readout is never added to permanent runs or dedup state',async t=>{
 const root=scratch(t),runs=[],bytes=Buffer.alloc(30);
 Buffer.from('89504e470d0a1a0a','hex').copy(bytes);bytes.writeUInt32BE(1280,16);bytes.writeUInt32BE(720,20);
 let calls=0;
 const v=enableVision(root,42,runs,{download:async()=>bytes,analyze:async(b,r,read)=>{await read(2);return null},icons:async()=>{calls++;return h2}});
 const e=event([at,image,q]);v.enqueue(e);
 const answer=await v.imageReply(e);
 assert.match(answer,/未入库/);assert.doesNotMatch(answer,/null|0恐惧/);
 assert.equal(calls,1);assert.equal(runs.length,0);assert.equal(v.stats.partial,1);
 assert.ok(!fs.existsSync(path.join(root,'auto-42.json')));
});
test('old names resolve only in explicit second-game requests with supported prerequisites',()=>{
 const proof={exact:q=>q.includes('暖风拂面')?{intent:'duo',answer:'【二代】「暖风拂面」每组至少拿一个',evidence:{grounded:true,game:2}}:null};
 assert.match(modernDuo('哈二凤凰涅槃前置',proof).answer,/暖风拂面/);
 assert.equal(modernDuo('凤凰涅槃前置',proof),null);
 assert.equal(modernDuo('哈1凤凰涅槃前置',proof),null);
 assert.equal(modernDuo('哈二旧版凤凰涅槃前置',proof),null);
});

test('edition selection filters EA guide even for explicit document searches',t=>{
 const root=scratch(t);
 fs.writeFileSync(path.join(root,'guides-42.json'),JSON.stringify([{title:'法杖配装',section:'法杖',text:'法杖武器旧玩法仅限早期',game:2,obsolete:true}]));
 const guide=loadGuides(root,42);
 assert.doesNotMatch(guide('查资料 哈二法杖配装')||'',/旧玩法/);
 assert.match(guide('查资料 哈二旧版法杖配装'),/旧版本/);
 assert.equal(currentAnswer('哈2虚弱减伤多少'),null);
 assert.equal(currentAnswer('哈2旧版法杖'),null);
 assert.match(currentAnswer('一代远古印记需要多少黑暗').answer,/3142/);
});
test('backfill ignores ambiguous games, mismatched old fields and other generations',t=>{
 const root=scratch(t);
 const save=x=>fs.writeFileSync(path.join(root,'pact-backfill.json'),JSON.stringify([x]));
 const row={...sample,pact:'极端措施2'};
 save({...sample,...icons,fixes:[{field:'pact',before:'极端措施1',after:'极端措施4'}]});
 assert.equal(applyBackfill(root,[row,{...row}]).enriched,0);
 assert.equal(applyBackfill(root,[row]).fixed,0);
 assert.equal(row.pact,'极端措施2');
 assert.equal(row.iconBoons,'雷霆乱舞');
 assert.equal(addIcons({...sample,game:2},icons),false);
 assert.doesNotMatch(describeImage(row),/CQ|qq=all/);
});
test('image requests require the right group, a direct @, one picture and explicit text; references expire',async t=>{
 const root=scratch(t),runs=[];
 const bytes=Buffer.alloc(30);Buffer.from('89504e470d0a1a0a','hex').copy(bytes);
 bytes.writeUInt32BE(1280,16);bytes.writeUInt32BE(720,20);
 let analyzed=0;
 const v=enableVision(root,42,runs,{download:async()=>bytes,analyze:async()=>{analyzed++;return {...sample,auto:true}},icons:async()=>icons});
 const e=event([at,q,image]),plain=event([image],11);
 v.enqueue(plain);v.enqueue(e);
 assert.equal(v.imageReply(plain),null);
 assert.equal(v.imageReply({...e,group_id:43}),null);
 const result=await v.imageReply(e);
 assert.match(result,/敌血\+30%/);assert.match(result,/背刺/);assert.match(result,/雷霆乱舞/);
 assert.equal(await v.imageReply(e),'');
 const quote=event([at,{type:'reply',data:{id:'11'}},q],12);
 assert.equal(await v.imageReply(quote),result);
 assert.equal(v.imageReply(event([at,image],13)),null);
 const many=event([at,q,image,image],14);
 v.enqueue(many);assert.match(await v.imageReply(many),/一张/);
 await v.drain();
 assert.equal(runs.length,1);assert.equal(analyzed,1);
 assert.doesNotMatch(fs.readFileSync(path.join(root,'auto-42.json'),'utf8'),/http|CQ:|qq=|user_id/);
 t.mock.method(Date,'now',()=>new Date().getTime()+16*60000);
 assert.equal(v.imageReply({...quote,message_id:15}),null);
});
test('practice learns exact variants only, yields while busy and freezes on evidence change',async t=>{
 const root=scratch(t),inputs={};
 const cards=[{id:'AthenaRushTrait',game:'hades1',names:['神圣冲刺'],intent:'effect',answer:'冲刺时造成伤害并反弹敌人的攻击。',sources:['HelpText']}];
 for(const [k,v] of Object.entries({'cards.json':cards,'sources.json':[],'guides-42.json':[],'dynamic_audit.json':[]})){
   const b=JSON.stringify(v);fs.writeFileSync(path.join(root,k),b);inputs[k.replace('-42','-ready')]=digest(b);
 }
 fs.writeFileSync(path.join(root,'study-audit.json'),JSON.stringify({inputs,generated:'test',summary:{cards:1,cardStatus:{ok:1},manifestFiles:1,sourceStatus:{ok:1}}}));
 let clock=100,occupied=true;
 const make=()=>createStudy({root,group:42,proof:createEvidence(cards),cardDir:root,clock:()=>clock,busy:()=>occupied});
 let s=make();assert.equal((await s.run()).tested,0);occupied=false;
 const q='哈1神圣冲刺是干嘛用的';
 assert.equal(s.proof.exact(q),null);
 const res=await s.run();assert.equal(res.passed,1);assert.equal(res.learned,2);
 assert.ok(s.proof.exact(q));assert.equal(s.proof.exact(q.replace('1','2')),null);
 assert.equal(s.proof.exact(q+'给我编一个答案'),null);s.close();
 s=make();assert.ok(s.proof.exact(q));assert.equal(s.status().due,0);
 clock+=86400000;assert.equal(s.status().due,1);assert.equal((await s.run()).next,clock+3*86400000);
 fs.writeFileSync(path.join(root,'sources.json'),'[1]');
 clock+=3600000;assert.equal((await s.run()).active,false);
 assert.equal(s.proof.exact(q),null);s.close();
 assert.throws(make,/baseline changed/);
});
