import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {coachAnswer} from './v310-coach.js';
import {rejectedCards} from './v38-card-gate.js';
import {videoReader,learnedVideo,segment,videoAnswer} from './v32-video.js';

function fixture(t){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'video-reader-'));
 fs.mkdirSync(path.join(root,'v39'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
 return {dir:pathToFileURL(root+path.sep),write:(f,data)=>fs.writeFileSync(path.join(root,f),JSON.stringify(data))};
}
test('one query sees one generation during initial migration and later rollovers',t=>{
 const {dir,write}=fixture(t);
 write('verified35.json',{id:1});write('approved.json',{id:1});
 const legacy=videoReader(dir);
 assert.equal(legacy('verified35.json').id,1);
 write('v39/answers.json',{generation:'first',cards:{id:1},short:{id:1}});
 write('verified35.json',{id:2});write('approved.json',{id:2});
 assert.equal(legacy('approved.json').id,1);
 const current=videoReader(dir);
 assert.equal(current('verified35.json').id,1);
 write('v39/answers.json',{generation:'second',cards:{id:2},short:{id:2}});
 assert.equal(current('approved.json').id,1);
 assert.equal(videoReader(dir)('approved.json').id,2);
});
test('invalid snapshot does not expose a half published candidate',t=>{
 const {dir,write}=fixture(t);
 const good={mid:95452931,game:1,weapon:'盾3',tip:'先用飞盾压住目标再侧移召回',bv:'BV1234567890',date:1};
 write('approved.json',{good});
 assert.match(learnedVideo('盾三最新打法',1,dir).answer,/飞盾/);
 for(const invalid of [null,{}, {generation:'x',short:{good},cards:[]}]){
  write('v39/answers.json',invalid);
  assert.equal(learnedVideo('盾三最新打法',1,dir),null);
 }
});

const profiles=JSON.parse(fs.readFileSync(new URL('./v310-profiles.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
const rows=profiles.flatMap(p=>['coach-summary','coach-alternative'].map((kind,i)=>({
 ...p,kind,mid:95452931,game:p.weapon==='黑4'?2:1,verified:true,page:1,start:p.stamp,
 source:'a'.repeat(64),tip:p.topic+'：'+(i?'拿不到时的替代思路：'+p.parts[4]:p.parts.slice(0,4).join('。'))
})));
test('a specific topic beats insertion order, even for two kinds of the same video',()=>{
 const scenarios=[
  ['盾三酒特选什么求援','盾三酒特求援',false],
  ['盾三战特什么时候换耳环','盾三战特耳环',false],
  ['盾三慧特为什么要反弹','盾三慧特',false],
  ['盾三慧特打冥王怎么躲','盾三慧特爹战',false],
  ['盾三酒特怎么转向','盾三酒特转向',false],
  ['盾三海特没出海雷怎么办','盾三海特海雷',true],
  ['盾三酒特求援没拿到海大怎么办','盾三酒特求援',true]
 ];
 for(const [q,topic,alt] of scenarios){
  assert.equal(coachAnswer(q)?.topic,topic,q);
  const expected=rows.find(x=>x.topic===topic&&x.kind===(alt?'coach-alternative':'coach-summary'));
  for(const order of [rows,[...rows].reverse()]){
   const result=segment(q+'视频笔记',1,order);
   assert.ok(result?.answer.includes(expected.tip),q);
   assert.ok(result.answer.includes(expected.bv),q);
  }
 }
});
test('all reviewed video topics retrieve their summary when cards are reversed',()=>{
 for(const row of rows.filter(x=>x.kind==='coach-summary')){
  const answer=segment(row.topic+'视频笔记',row.game,[...rows].reverse());
  assert.ok(answer?.answer.includes(row.tip),row.topic);
 }
});
test('reject the wrong slot, unverified data and opposite advice when the topic is absent',()=>{
 const pick=(topic,kind)=>rows.find(r=>r.topic===topic&&r.kind===kind);
 const main=pick('盾三慧特','coach-summary');
 const alternate=pick('盾三慧特','coach-alternative');
 const other=pick('盾三猎特','coach-summary');
 for(const sample of [[other],[alternate],[{...main,verified:false},other],[{...main,mid:12},other]]){
  assert.equal(segment('盾三慧特视频笔记',1,sample),null);
 }
 assert.equal(segment('盾三慧特拿不到怎么替代视频笔记',1,[main]),null);
 assert.equal(segment('盾三慧特和猎特视频笔记',1,[main,other]),null);
 assert.equal(segment('盾三视频笔记',1,[alternate]),null);
});
test('a request naming a correction or mechanic takes precedence over a build summary',()=>{
 const base=rows.find(x=>x.topic==='盾三慧特');
 const correction={...base,kind:'correction',tip:'神圣盾卫在受伤后触发，不能主动释放。'};
 const mechanic={...base,kind:'mechanic',tip:'片段相关机制：炫目之光，反弹效果可以施加暴露。'};
 for(const fact of [correction,mechanic]){
  const name=fact===correction?'神圣盾卫':'炫目之光';
  const result=segment('盾三慧特'+name+'分段笔记',1,[base,fact]);
  assert.ok(result.answer.includes(fact.tip));
 }
});
test('publish gate probes both answer types for all profiles',()=>{
 // The short 雷特 profile only reports a result. coach39 replaces
 // it with a concrete static-discharge plan before publication.
 const rejected=rejectedCards(rows).map(i=>[rows[i].topic,rows[i].kind]);
 assert.deepEqual(rejected,[['盾三雷特','coach-alternative']]);
});
test('a segment miss cannot turn into an unrelated short build or generic tutorial',t=>{
 const {dir,write}=fixture(t);
 const other=rows.find(r=>r.topic==='盾三猎特'&&r.kind==='coach-summary');
 write('verified35.json',{other});
 write('approved.json',{other:{...other,tip:'盾三猎特先清小怪并让飞盾留在厚血目标身边。'}});
 for(const q of ['盾三慧特视频笔记','B站盾三慧特最新打法','盾三慧特视频技巧','盾三慧特没拿到的视频教学'])
  assert.equal(videoAnswer(q,dir),null,q);
 assert.match(videoAnswer('B站盾三猎特最新打法',dir).answer,/猎特/);
 assert.match(videoAnswer('B站宙斯盾连招',dir).answer,/反向/);
});
test('explicit video fallback questions require the reviewed alternative for the exact topic',t=>{
 const {dir,write}=fixture(t);
 const q='B站盾三海特没出海雷怎么办';
 const card=rows.find(x=>x.topic==='盾三海特海雷'&&x.kind==='coach-alternative');
 const other=rows.find(x=>x.topic==='盾三慧特'&&x.kind==='coach-alternative');
 write('verified35.json',{other,card});
 for(const question of [q,'Mysterra盾三海特没出海雷怎么办','盾三海特视频里没出海雷怎么办']){
  const result=videoAnswer(question,dir);
  assert.ok(result?.answer.includes(card.tip),question);
  assert.ok(result.answer.includes(card.bv));
 }
 for(const question of ['盾三海特没出海雷怎么办',q+'账号',q+'播放量',q+'下载',q+'还是慧特'])assert.equal(videoAnswer(question,dir),null,question);
 for(const invalid of [{verified:false},{kind:'coach-summary'},{bv:other.bv+'x'},{mid:0},{game:2}]){
  write('verified35.json',{other,card:{...card,...invalid}});
  assert.equal(videoAnswer(q,dir),null);
 }
});
test('video fallback must mention the missing component, including both when requested',()=>{
 const base=rows.find(x=>x.topic==='盾三慧特'&&x.kind==='coach-alternative');
 const dash={...base,tip:'缺神圣冲刺先架盾挡正面飞弹，留冲刺躲近战。'};
 const call={...base,tip:'缺慧大就等安全窗口再输出，别强行换血。'};
 const q='视频里盾三慧特已有慧大但缺慧冲怎么办';
 assert.equal(segment(q,1,[call]),null);
 assert.ok(segment(q,1,[call,dash])?.answer.includes(dash.tip));
 const both='盾三慧特慧冲和慧大都没拿到视频笔记';
 assert.equal(segment(both,1,[call,dash]),null);
 assert.ok(segment(both,1,[{...base,tip:dash.tip+call.tip}]));
});
test('a named support boon needs an actionable fallback, not a mention or a pickup time',()=>{
 const base=rows.find(x=>x.topic==='盾三慧特'&&x.kind==='coach-alternative');
 const q='盾三慧特没慧冲怎么办视频笔记';
 const good={...base,tip:'缺神圣冲刺时，先举盾挡住正面飞弹，留下冲刺躲近战。'};
 for(const tip of [
  '这局第三层才拿到慧冲，先练飞盾留场。缺慧大就等下一轮。',
  '已经有慧冲时先冲刺反弹，再召回飞盾。',
  '这局没拿到慧冲，缺慧大就等安全窗口再输出。',
  '慧冲没拿到。没有慧大时先举盾挡住飞弹。',
  '这局没慧冲，第三层才拿到慧大，最后也通关了。',
  '没有慧冲时，这局先拿到慧大，第三层才补慧冲。',
  '这局并不缺慧冲，先冲刺反弹再收盾。'
 ]){
  assert.equal(segment(q,1,[{...base,tip}]),null,tip);
  assert.ok(segment(q,1,[{...base,tip},good])?.answer.includes(good.tip),tip);
 }
});
test('reviewed conditional actions survive punctuation, aliases and follow-up sentences',()=>{
 for(const [topic,part,tip] of [
  ['盾三慧特','慧大','缺雅典娜之援就等安全窗口再输出。'],
  ['盾三战特','灭顶','没拿到灭顶之灾的替代思路：用飞盾穿过一排敌人分散挂厄运。'],
  ['盾三雷特','爆裂','没有爆裂回旋怎么办？这局就是无爆裂回旋通关。替代思路：先拿静电释放，再补求援。'],
  ['剑二慧普','双刃','没拿到双刃击剑怎么办？先用特攻打开暴击窗口，接单次冲刺攻击。'],
  ['盾四酒投','额外血石','没拿到额外血石的替代思路：少量装弹，等敌人聚拢再冲。']
 ]){
  const base=rows.find(x=>x.topic===topic&&x.kind==='coach-alternative');
  assert.ok(segment(topic+'没拿到'+part+'怎么办视频笔记',1,[{...base,tip}]),topic);
 }
});
test('explicit missing core cannot borrow an auxiliary-only fallback',()=>{
 for(const [topic,core,aux,tip] of [
  ['盾三酒特','醉酒乱舞','烈酒入喉','没拿到醉酒乱舞时，先换冰特减速，别等醉酒叠层。'],
  ['盾三战特','痛苦诅咒','灭顶之灾','没拿到痛苦诅咒可先用冰特减速或慧特反弹。'],
  ['盾三慧特','神圣乱舞','混沌乱舞','缺慧冲先靠架盾挡正面飞弹。连慧特都没出，改冰特控场或雷特补伤害。']
 ]){
  const auxCard=rows.find(x=>x.topic===topic&&x.kind==='coach-alternative');
  const coreCard={...auxCard,tip};
  for(const q of [topic+'拿不到怎么办',topic+'有'+aux+'没拿'+core+'怎么办',topic+'没拿到'+core+'怎么办']){
   const question=q+'视频笔记';
   assert.equal(segment(question,1,[auxCard]),null,q);
   assert.ok(segment(question,1,[auxCard,coreCard])?.answer.includes(tip),q);
  }
  assert.ok(segment(topic+'没拿到'+aux+'怎么办视频笔记',1,[coreCard,auxCard])?.answer.includes(auxCard.tip),topic);
 }
 assert.match(coachAnswer('盾三酒特有烈酒没拿酒特怎么办').answer,/没拿到醉酒乱舞/);
});
test('a build prefix immediately before a missing support is not a missing core',()=>{
 for(const [topic,tip] of [
  ['盾三战特','盾三战特没拿到灭顶之灾的替代思路：用飞盾穿过一排敌人分散挂厄运。'],
  ['盾三酒特','盾三酒特拿不到烈酒入喉怎么办？替代思路：优先升醉酒乱舞，打首领缺爆发可补波塞冬之援。'],
  ['剑二慧普','剑二慧普没拿到双刃击剑怎么办？先用特攻打开暴击窗口，接单次冲刺攻击。']
 ]){
  const card={...rows.find(x=>x.topic===topic&&x.kind==='coach-alternative'),tip};
  assert.equal(segment(topic+'拿不到怎么办视频笔记',1,[card]),null,topic);
  assert.ok(segment(topic+'有什么替代思路视频笔记',1,[card]),topic);
 }
});
test('publication rejects timing and result-only alternatives even with an unrelated warning',()=>{
 const base=rows.find(x=>x.topic==='盾三慧特'&&x.kind==='coach-alternative');
 const weak=[
  '这局第三层才补慧冲和慧大。近战挥砍仍要躲。',
  '没有慧冲，最后也顺利通关。先练走位。',
  '没有慧冲也能打，体系仍可独立运转。',
  '这局先拿到了神圣乱舞，随后拿到慧冲。',
  '没拿到慧冲就看情况，灵活应对。'
 ].map(text=>({...base,tip:'盾三慧特拿不到时的替代思路：'+text}));
 assert.deepEqual(rejectedCards(weak),Object.keys(weak));
});
test('progress reports only validated counts and separates blocked and archived cards',t=>{
 const {dir,write}=fixture(t);
 const status={author:95452931,completedFull:3,counts:{review:1},error:'private',last:'private'};
 const ask=mechanics=>{
  write('status.json',{...status,mechanics});
  const {answer,evidence}=videoAnswer('视频学习进度',dir);
  assert.equal(evidence.chars,answer.length);
  assert.doesNotMatch(answer,/private|NaN|undefined/);
  return answer;
 };
 assert.match(ask({blocked:2,archived:1,details:'private'}),/发布受阻 2 张，已归档待复核 1 张/);
 assert.match(ask({blocked:0,archived:null}),/发布受阻 0 张，已归档待复核 暂不可用/);
 assert.doesNotMatch(ask({blocked:-1,archived:'private'}),/-1|private/);
 assert.doesNotMatch(ask(undefined),/发布受阻/);
});
test('progress separates learning, review and publishing retries and ignores the legacy review total',t=>{
 const {dir,write}=fixture(t);
 const ask=reviewQueue=>{
  write('status.json',{author:95452931,counts:{review:99,retry:4},reviewQueue});
  return videoAnswer('视频学习进度',dir).answer;
 };
 const answer=ask({due:2,reviewRetry:3,publishRetry:1,reason:'private'});
 assert.match(answer,/待复核 2 条，复核重试 3 条，发布重试 1 条/);
 assert.match(answer,/学习重试 4 条/);
 assert.doesNotMatch(answer,/99|private/);
 assert.match(ask(null),/复核队列暂不可用/);
 assert.match(ask(undefined),/待复核 99 条/);
});
test('weapon aliases retrieve the same verified segment, page and timestamp as numbered forms',t=>{
 const {dir,write}=fixture(t);
 write('verified35.json',rows);
 for(const [name,id,topic] of [
  ['宙斯盾','盾3','神圣乱舞'],['贝奥武夫盾','盾4','酒投'],['贝奥盾','盾4','海投'],
  ['阿喀琉斯矛','矛2','暴雨'],['赫斯提亚炮','炮3','狙击'],['狙击炮','炮3','狙击'],
  ['关羽矛','矛4','横扫'],['湿婆形态','黑4',''],['黑甲四','黑4','']
 ]){
  const numbered=videoAnswer(id+topic+'视频笔记',dir);
  assert.ok(numbered,id+topic);
  assert.deepEqual(videoAnswer(name+topic+'视频笔记',dir),numbered,name);
 }
 for(const q of ['哈二宙斯盾神圣乱舞视频笔记','哈一湿婆形态视频笔记','宙斯盾和阿喀琉斯矛视频笔记','盾3和贝奥盾视频笔记']){
  assert.equal(videoAnswer(q,dir),null,q);
 }
});
test('alias questions keep named missing components and reject unrelated cards',()=>{
 const card=rows.find(x=>x.topic==='盾三海特海雷'&&x.kind==='coach-alternative');
 const question='B站宙斯盾海特没出海雷怎么办';
 assert.deepEqual(segment(question,1,[card]),segment(question.replace('宙斯盾','盾3'),1,[card]));
 assert.equal(segment(question,1,rows.filter(r=>r!==card)),null);
});
test('alias and numbered forms agree on latest short lessons without conflating two weapons',t=>{
 const {dir,write}=fixture(t);
 write('approved.json',{sample:{mid:95452931,game:1,weapon:'炮3',bv:'BV1T6c3euEKr',
  tip:'开枪后立即手动换弹，趁换弹移动到安全位置。'}});
 const baseline=videoAnswer('B站炮三最新打法',dir);
 assert.equal(baseline?.evidence.retrieval,'local-video');
 assert.deepEqual(videoAnswer('B站赫斯提亚炮最新打法',dir),baseline);
 assert.deepEqual(videoAnswer('B站狙击炮（炮3）最新打法',dir),baseline);
 assert.equal(videoAnswer('B站赫斯提亚炮和宙斯盾最新打法',dir),null);
});
test('questions about the actual run cannot use a hypothetical or a different upload',t=>{
 const {dir,write}=fixture(t);
 const pick=(topic,kind)=>rows.find(x=>x.topic===topic&&x.kind==='coach-'+kind);
 const base=pick('盾三海特','summary');
 const other={...pick('盾三海特海雷','alternative'),tip:'这局没出海雷，先保证海特覆盖，继续把敌人推向墙角。'};
 const advice={...pick('盾三海特','alternative'),tip:'如果这局没出海雷，先保证海特覆盖，继续把敌人推向墙角。'};
 const known={...pick('盾三战特','summary'),tip:'盾三战特：这局用痛苦诅咒配不可终日，没出灭顶之灾，前期靠混沌乱舞补直伤。'};
 write('verified35.json',{base,other,advice,known});
 for(const q of ['宙斯盾海特原视频里没出海雷吗','B站盾三海特这局有没有拿到海雷','视频里盾三海特拿到海雷了吗']){
  assert.equal(videoAnswer(q,dir),null,q);
 }
 const answer=videoAnswer('盾三战特视频里拿到灭顶之灾了吗',dir)?.answer;
 assert.match(answer,/没出灭顶之灾/);
 assert.ok(answer.includes(known.bv));
 assert.ok(videoAnswer('盾三海特视频里没出海雷怎么办',dir)?.answer.includes(other.bv));
});
test('two pickup questions keep opposite outcomes and cannot import evidence from a different BV',()=>{
 const base=rows.find(r=>r.topic==='盾三战特'&&r.kind==='coach-summary');
 const known={...base,tip:'盾三战特：这局用痛苦诅咒配不可终日，没出灭顶之灾，前期靠混沌乱舞补直伤。'};
 const question='盾三战特视频里拿到不可终日和灭顶之灾了吗';
 const answer=segment(question,1,[known])?.answer;
 assert.match(answer,/配不可终日，没出灭顶之灾/);
 assert.doesNotMatch(answer,/无法确认|前期靠/);
 assert.equal(segment(question,1,[base,{...known,bv:'BV0000000001'}]),null);
 assert.equal(segment(question,2,[known]),null);
});
test('run evidence keeps the complete source check but displays only requested pickups',()=>{
 const wisdom=rows.find(r=>r.topic==='盾三慧特'&&r.kind==='coach-summary');
 const war=rows.find(r=>r.topic==='盾三战特'&&r.kind==='coach-summary');
 const cards=[
  {...wisdom,tip:'盾三慧特：这局第三层才补慧冲和慧大，没拿混沌乱舞。'},
  {...war,tip:'盾三战特：这局用痛苦诅咒配不可终日，没出灭顶之灾，前期靠混沌乱舞补直伤。'}
 ];
 for(const [topic,parts,need,omit] of [
  ['盾三慧特','慧冲和混沌乱舞',/第三层才补慧冲.*没拿混沌乱舞/,/慧大/],
  ['盾三慧特','慧大与海雷',/第三层才补慧大.*海雷.*无法确认/,/慧冲|混沌乱舞/],
  ['盾三慧特','慧冲、慧大和混沌乱舞',/第三层才补慧冲和慧大.*没拿混沌乱舞/,/无法确认/],
  ['盾三慧特','混沌乱舞',/没拿混沌乱舞/,/第三层|慧冲|慧大/],
  ['盾三慧特','神圣冲刺和慧冲',/第三层才补慧冲/,/慧大|混沌乱舞|慧冲.*慧冲/],
  ['盾三战特','不可终日',/不可终日/,/灭顶之灾|痛苦诅咒|混沌乱舞/],
  ['盾三战特','灭顶',/没出灭顶之灾/,/不可终日|痛苦诅咒|混沌乱舞/]
 ]){
  const result=segment(topic+'视频里拿到'+parts+'了吗',1,cards);
  assert.match(result?.answer,need,parts);
  assert.doesNotMatch(result.answer,omit,parts);
  assert.equal(result.evidence.chars,result.answer.length);
 }
 const partial={...wisdom,tip:'盾三慧特：这局第三层才补慧冲和慧大。'};
 assert.equal(segment('盾三慧特视频里拿到慧冲了吗',1,[partial]),null);
});
test('additional run facts stay bound to the demonstrated build and preserve timing',()=>{
 const sample=topic=>rows.find(x=>x.topic===topic&&x.kind==='coach-summary');
 const hunter={...sample('盾四猎投'),tip:'本局前期慧冲保命，第三层才补猎普。'};
 const spear={...sample('矛二冰普'),kind:'coach-alternative',tip:'矛二冰普拿不到时的替代思路：这局改拿延展锐矛，距离不稳时可拉开打。作者推荐第二锤三重刺击。'};
 const q='贝奥盾猎投视频里拿到慧冲和猎普了吗';
 const ans=segment(q,1,[hunter]);
 assert.match(ans.answer,/前期用慧冲保命，第三层才补猎普/);
 assert.equal(segment(q,2,[hunter]),null);
 assert.equal(segment(q,1,[{...hunter,bv:spear.bv}]),null);
 assert.equal(segment(q,1,[{...hunter,tip:'如果本局前期慧冲保命，第三层才补猎普。'}]),null);
 const result=segment('阿喀琉斯矛冰普视频里拿到延展锐矛和三重刺击了吗',1,[spear]);
 assert.match(result.answer,/改拿延展锐矛。三重刺击是否拿到，现有记录无法确认/);
 assert.doesNotMatch(result.answer,/推荐第二锤/);
});
test('pickup timing keeps approximate observations and does not turn advice into history',()=>{
 for(const [topic,question,expected,unknown] of [
  ['剑一极速','第几层拿的静电释放',/第一层拿到静电释放/,false],
  ['盾三战特耳环','什么时候换的耳环',/离开第三层/,false],
  ['盾三海特海雷','浪刀是第几层拿到的',/很早拿到浪如刀割/,true],
  ['盾三零镜','第几层拿到肉干的',/终战前拿到奇美拉肉干/,true],
  ['盾四猎投','什么时候补的猎普',/第三层才补猎普/,false],
  ['盾四猎投','慧冲第几层拿的',/前期用慧冲保命/,true]
 ]){
  const row=rows.find(x=>x.topic===topic&&x.kind==='coach-summary');
  const result=segment(topic+'视频里'+question,1,[row]);
  assert.match(result?.answer,expected,topic);
  assert.equal(result.answer.includes('具体层数未记录'),unknown,topic);
  assert.ok(result.answer.includes(row.bv));
 }
 const base=rows.find(x=>x.topic==='剑一极速'&&x.kind==='coach-summary');
 assert.equal(segment('剑一极速视频里第几层拿的静电释放',1,[{...base,tip:'剑一极速推荐第一层拿到静电释放，方便叠加伤害。'}]),null);
 for(const tail of ['','？'])assert.equal(segment('剑一极速视频里建议什么时候拿静电释放'+tail,1,[base]),null);
 const earring=rows.find(x=>x.topic==='盾三战特耳环'&&x.kind==='coach-summary');
 assert.match(segment('盾三战特视频里什么时候换的耳环',1,[earring])?.answer,/离开第三层/);
 assert.equal(segment('盾三战特原视频里什么时候换的耳环',1,[earring]),null);
});
test('a video anchor is not the pickup time, and a zero profile stamp is not an event',()=>{
 const base=rows.find(r=>r.topic==='剑一极速'&&r.kind==='coach-summary');
 for(const q of ['剑一极速视频里几分几秒拿到静电释放','剑一极速视频里静电释放是第几分钟拿的']){
  const answer=segment(q,1,[{...base,start:75}])?.answer;
  assert.match(answer,/第一层拿到静电释放/);
  assert.match(answer,/具体时间未记录/);
  assert.match(answer,/片段起点.*1:15/);
 }
 const absent={...rows.find(x=>x.topic==='盾三战特'&&x.kind==='coach-summary'),tip:'这局用痛苦诅咒配不可终日，没出灭顶之灾。'};
 const negative=segment('盾三战特视频里几分几秒拿到灭顶之灾',1,[absent]);
 assert.match(negative.answer,/没出灭顶之灾/);
 assert.doesNotMatch(negative.answer,/具体时间未记录/);
 const unstamped=segment('剑一极速视频里第几层拿的静电释放',1,[{...base,start:0}]);
 assert.match(unstamped.answer,/第一层拿到静电释放/);
 assert.doesNotMatch(unstamped.answer,/0:00/);
 assert.match(unstamped.answer,/未标注片段起点/);
 for(const bad of [{page:0},{start:-1}]){
  assert.equal(segment('剑一极速视频笔记',1,[{...base,...bad}]),null);
 }
});
test('automatic reload questions cannot retrieve the manual cannon drill',t=>{
 const {dir,write}=fixture(t);
 write('verified35.json',rows);
 const manual=videoAnswer('炮三手动换弹视频笔记',dir);
 assert.match(manual.answer,/手动换弹/);
 for(const q of ['炮三自动换弹视频笔记','B站赫斯提亚炮自动装填连招','炮三等自动换弹怎么练视频技巧']){
  assert.equal(videoAnswer(q,dir),null,q);
 }
});

test('V313 generic tutorial synonyms do not relax specific build, run or timing evidence',()=>{
 for(const q of ['视频里盾3怎么玩','视频中盾3怎么玩','Mysterra的视频中盾3怎么玩','视频里面盾三如何玩','视频当中盾3怎么操作']){
  const hit=videoAnswer(q);
  assert.match(hit?.answer||'',/盾冲连击/,'missing '+q);
  assert.match(hit.answer,/BV1PtKHzKE6R/);
 }
 for(const q of ['视频中盾三慧特几分几秒拿的慧冲','视频中盾3这局拿过酒特吗','视频中盾三和矛二怎么玩','视频中二代盾3怎么玩','视频里盾三雷特怎么玩']){
  assert.doesNotMatch(videoAnswer(q)?.answer||'',/BV1PtKHzKE6R/);
 }
 assert.match(videoAnswer('mysterra怎么玩弓4').answer,/不能确认/);
});
test('V313 overview has sourced lessons and is not an answer for unmentioned or unrelated authors',()=>{
 const a=videoAnswer('mysterra的视频教了我们什么');
 assert.match(a.answer,/盾冲连击/);assert.match(a.answer,/BV1PtKHzKE6R/);
 assert.match(a.answer,/黑4/);
 for(const q of ['你知道什么','my几点直播','其他人的视频教了我们什么','Mysterra账号是多少'])assert.equal(videoAnswer(q),null,q);
});
