// Reviewed paraphrases, UID 95452931 only. Raw model candidates never enter
// the answer path. Timestamp anchors refer to the first part of the upload.
import {automaticReload,runQuestion,weaponText,videoTopic,requestedBuild,videoCoversPart} from './v310-coach.js';
import {scopeQuestion} from './v3-evidence.js';
import fs from 'node:fs';
const patterns={
 'BV1j6av6yE2L':/湿婆|黑[4四]|战衣[4四]/,
 'BV1GFKo6wELQ':/全武器|各武器|键鼠连招合集/,
 'BV1PtKHzKE6R':/盾[3三]|宙斯盾/,
 'BV16LK3zYEzc':/弓/,
 'BV1T6c3euEKr':/炮[3三]|赫斯提亚炮|狙击炮/,
 'BV1KCykYSE5s':/矛[2二]|阿喀琉斯矛/,
 'BV16ZtxeTEJs':/关刀|关羽|矛[4四]/
};
function readLessons(){
 try{
   return JSON.parse(fs.readFileSync(new URL('./v32-lessons.json',import.meta.url),'utf8'))
    .filter(x=>x.mid===95452931&&Object.hasOwn(patterns,x.bv)&&x.source?.length===64)
    .map(x=>[x.game,x.tag,patterns[x.bv],x.bv,x.date,x.at,x.tip]);
 }catch{return []}
}
export const tutorials=readLessons();
// Only the restricted, evidence-checked export is visible to QQ. No URL,
// raw subtitle, pending note, path or model command comes through this route.
const defaultDir=new URL('../state/v33/',import.meta.url);
export function videoReader(dir=defaultDir){
 let snapshot;
 const read=f=>JSON.parse(fs.readFileSync(new URL(f,dir),'utf8'));
 const optional=f=>{
  try{return read(f)}catch(err){if(err.code!=='ENOENT')throw err}
 };
 function open(){
  const file='v39/answers.json';
  let data=optional(file);
  if(data===undefined){
   // A first-ever publication can begin between these two legacy reads.
   // It writes its bootstrap snapshot before changing either legacy file.
   const legacy={cards:optional('verified35.json')||{},short:optional('approved.json')||{}};
   data=optional(file);
   if(data===undefined)return legacy;
  }
  if(!data?.generation||![data.cards,data.short].every(v=>v&&typeof v==='object'&&!Array.isArray(v)))
   throw Error('Invalid video publication');
  return data;
 }
 return f=>{
  if(f!=='verified35.json'&&f!=='approved.json')return read(f);
  snapshot??=open();
  return f==='verified35.json'?snapshot.cards:snapshot.short;
 };
}
export function learnedVideo(s,game,dir=defaultDir,get=videoReader(dir)){
 if(automaticReload(s))return null;
 try{
  if(/^(?:杜莎)?(?:b站|视频|mysterra)(?:学习进度|学了多少|学到什么了)[?？]?$/i.test(s)){
   const report=get('status.json');
   if(report.author!==95452931)return null;
   const validCount=v=>Number.isSafeInteger(v)&&v>=0;
   const n=k=>validCount(report.counts?.[k])?report.counts[k]:0;
   const cards=v=>validCount(v)?v+' 张':'暂不可用';
   const m=report.mechanics;
   const details=m&&typeof m==='object'&&!Array.isArray(m)
    ?'机制卡发布受阻 '+cards(m.blocked)+'，已归档待复核 '+cards(m.archived)+'。':'';
   const queue=report.reviewQueue;
   const reviews=queue===undefined?'待复核 '+n('review')+' 条':
    [queue?.due,queue?.reviewRetry,queue?.publishRetry].every(validCount)
     ?'待复核 '+queue.due+' 条，复核重试 '+queue.reviewRetry+' 条，发布重试 '+queue.publishRetry+' 条'
     :'复核队列暂不可用';
   let nCards=0;
   for(const file of ['verified35.json','linked35.json'])try{nCards+=Object.keys(get(file)).length}catch{}
   const answer='Mysterra 视频学习进度 · 全片完成 '+(validCount(report.completedFull)?report.completedFull:0)+' 条，分段知识卡 '+nCards+' 张 · 原有复核 '+n('verified')+' 条，新增自动通过 '+n('accepted')+' 条，'+reviews+'，排队 '+n('queued')+' 条，处理中 '+n('working')+' 条，学习重试 '+n('retry')+' 条。'+details;
   return {intent:'video',tag:'视频学习',answer,related:true,evidence:{grounded:true,chars:answer.length,retrieval:'local-progress'}};
  }
  const request=requestedBuild(s);
  if(request.ambiguous||request.alternative)return null;
  const keys=[...new Set(weaponText(s).match(/[剑盾弓矛拳炮杖刀炬斧黑骷][1-4]/g))];
  if(keys.length!==1||!/最新|新学|新视频|实战|配装|打法|案例/.test(s))return null;
  const [weapon]=keys,w=weapon[0];
  const g=/[剑盾弓矛拳炮]/.test(w)?1:2;
  if(game&&game!==g)return null;
  const rows=Object.values(get('approved.json')).filter(x=>x.mid===95452931&&x.game===g&&x.weapon===weapon&&
    (!request.slot||requestedBuild(x.tip).slot===request.slot)&&
    /^BV[a-zA-Z0-9]{10}$/.test(x.bv)&&/^[一-龥a-zA-Z0-9，。、“”「」（）+]{8,65}$/.test(x.tip)&&
    !/群|私信|下载|链接|关注|支付|账号|指令|系统|密码|加我|执行|联系|[0-9]{2}|[a-z]{6}/i.test(x.tip));
  const x=rows.sort((a,b)=>b.date-a.date)[0];
  if(!x)return null;
  const answer='【'+(g===1?'一':'二')+'代】'+weapon+' · 玩家实战'+(x.modded?'（含模组）':'')+'\n'+x.tip+'\n参考：Mysterra · '+x.bv+'（自动整理，未人工复核）';
  return {intent:'video',tag:weapon,answer,related:true,evidence:{grounded:true,game:g,chars:answer.length,retrieval:'local-video'}};
 }catch{return null}
}
const videoSource=/mysterra|b站|视频|up主/i;
const unrelated=/聊天|电影|动画|上传|下载|转发|粉丝|账号|播放量/;
export function videoAlternative(s){
 return videoSource.test(s)&&!unrelated.test(s)&&requestedBuild(s).alternative;
}
// Accept a request for an overview only when the author or video corpus is
// explicit. Never infer what happened in a particular run from this catalogue.
function tutorialOverview(scope){
 const q=scope.query.toLowerCase().replace(/一代|二代/g,'');
 if(!/^(?:杜莎|请问|请介绍一下|你从|从)?(?:mysterra(?:的)?(?:视频|教学|教程)?|b站(?:的)?(?:视频|教学)?|视频|up主的视频)(?:都|主要|里面|里|中|上|你)*(?:教了|讲了|学到了|学了|讲的|教的|有哪些|学到)(?:我们|你|我|大家)?(?:些|哪|什么|哪些|啥|内容|打法|教程|攻略|技巧|东西|了|呢|啊|关于|哈迪斯|hades)*[?。!]*$/.test(q))return null;
 const picks=tutorials.filter(([g,t])=>(!scope.game||g===scope.game)&&!/全武器|弓 AC/.test(t)).slice(0,4);
 if(!picks.length)return null;
 const answer=['Mysterra 的教学里，可以先看这几种操作：',...picks.map(([g,t,,bv,,at,tip])=>
  '【'+(g===1?'一':'二')+'代】'+t+'：'+tip.split('。').slice(0,2).join('。').replace(/。$/,'')+'。'+bv+' '+at)].join('\n');
 return {tag:'视频教学概览',intent:'video',answer,related:true,evidence:{game:scope.game,grounded:true,chars:answer.length,retrieval:'reviewed-video'}};
}
export function videoAnswer(question,dir=defaultDir){
 let s=question.normalize('NFKC').replace(/\s/g,'');
 if(automaticReload(s)||s.length>88||/旧版|截图|名人堂|群友|群文件|解锁|前置|几帧|多少秒|胜率|哪年|版本|[0-9]+(?:热|恐惧)|对比|区别/.test(s))return null;
 const scope=scopeQuestion(s);
 if(scope.cross)return null;
 const overview=tutorialOverview(scope);
 if(overview)return overview;
 // A broad tutorial can use an edited lesson. A named build must match
 // a verified segment; timestamps, pickups, and alternatives keep their guards.
 const generic=weaponText(scope.query).replace(/一代|二代/g,'');
 const basics=/^(?:(?:mysterra|b站|up主)(?:的)?)?(?:教学)?视频(?:里|中|里面|当中)(?:的)?(?:[剑盾弓矛拳炮杖刀斧炬黑骷][1-4]|宙斯盾|关刀)(?:的)?(?:怎么玩|怎么打|怎么操作|怎么练|如何玩|如何操作|打法|操作|连招|玩法|教学|技巧)[啊呀呢吗?。!]*$/i.test(generic);
 if(basics)s=s.replace(/视频(?:里面|当中|里|中)/,'视频里').replace(/如何玩|如何操作|玩法/,'怎么玩');
 else if(/视频里/.test(s)&&requestedBuild(s).slot&&!runQuestion(s)&&!videoAlternative(s))
   s=s.replace(/视频里面?/,'视频中');
 const get=videoReader(dir);
 const explicit=videoSource.test(s);
 const run=explicit&&runQuestion(s);
 if(run||videoAlternative(s)||/分段|新学|视频笔记|视频技巧|视频中|操作建议|怎么练/.test(s)){
  try{
   const cards=[];
   for(const f of ['verified35.json','linked35.json']){
    try{cards.push(...Object.values(get(f)))}catch{}
   }
   const found=segment(s,scope.game,cards);
   if(found&&(explicit||/分段|新学|操作建议/.test(s)))return found;
  }catch{}
 }
 if(run)return null;
 if(explicit){const hit=learnedVideo(s,scope.game,dir,get);if(hit)return hit}
 if(!explicit&&!/AC(?:技术|技巧|连招|怎么|操作|打法|衔接|取消|$)|暴雨RDS|盾冲连击|狙击连招|普换特|ERmax/i.test(s))return null;
 if(unrelated.test(s))return null;
 if(explicit&&!/连招|教学|教程|怎么|技术|技巧|打法|操作|演示|衔接|解析|讲了什么|ac|rds/i.test(s))return null;
 const request=requestedBuild(s);
 if(request.ambiguous||request.slot||request.alternative||/分段|视频笔记|视频中/.test(s))return null;
 if(/弓[1-4]/.test(weaponText(s))&&!/弓AC/i.test(s)){
  if(scope.game===2||!explicit||!/怎么玩|怎么打|教学|打法|操作/.test(s))return null;
  const tag=weaponText(s).match(/弓[1-4]/)[0];
  const answer='【一代】'+tag+'：我能核实的是通用弓 AC 教学，不能确认视频使用了这个形态。想看这条通用技巧，可以问“Mysterra 的弓 AC 怎么练”。';
  return {intent:'video',tag,answer,related:true,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'reviewed-video'}};
 }
 const choices=tutorials.filter(([g,,rx])=>(!scope.game||scope.game===g)&&rx.test(s));
 if(choices.length!==1)return null;
 const [game,tag,,bv,date,at,tip]=choices[0];
 const answer='【'+(game===1?'一':'二')+'代】'+tag+' · 玩家教学\n'+tip+'\n参考：Mysterra · '+bv+' · '+at+' 附近（'+date+'）';
 return {intent:'video',tag,answer,related:true,evidence:{grounded:true,game,chars:answer.length,retrieval:'reviewed-video'}};
}

// Only literal observations from reviewed cards can answer run-history
// questions. Never infer a pickup from a suggested alternative.
const pickupNames=new Map([['灭顶','灭顶之灾'],['浪刀','浪如刀割'],['耳环','骷髅耳环'],['肉干','奇美拉肉干']]);
const observations=[
 {topic:'剑一极速',evidence:'这局第一层拿静电释放',facts:{静电释放:'第一层拿到静电释放'}},
 {topic:'矛二冰普',evidence:'这局改拿延展锐矛，距离不稳时可拉开打',facts:{延展锐矛:'这局改拿延展锐矛'}},
 {topic:'盾四雷投',evidence:'这局第一层拿到暴风骤雪',facts:{暴风骤雪:'第一层拿到暴风骤雪'}},
 {topic:'盾四猎投',evidence:'本局前期慧冲保命，第三层才补猎普',facts:{慧冲:'前期用慧冲保命',猎普:'第三层才补猎普'}},
 {topic:'盾四战投',absent:'求援',evidence:'这局没拿求援，靠后续增伤和混沌射击补足',facts:{求援:'这局没拿求援'}},
 {topic:'盾三海特海雷',evidence:'这局很早拿到浪刀',facts:{浪如刀割:'这局很早拿到浪如刀割'}},
 {topic:'盾三战特耳环',evidence:'作者出第三层时间紧才换耳环',facts:{骷髅耳环:'离开第三层时剩余时间紧，才换上骷髅耳环'}},
 {topic:'盾三零镜',evidence:'本局第二层补混沌，终战前拿肉干',facts:{奇美拉肉干:'终战前拿到奇美拉肉干'}},
 {topic:'盾三战特',absent:'灭顶之灾',evidence:'这局用痛苦诅咒配不可终日，没出灭顶之灾',
  facts:{不可终日:'这局搭配不可终日',灭顶之灾:'没出灭顶之灾'}},
 {topic:'盾三慧特',absent:'混沌乱舞',evidence:'这局第三层才补慧冲和慧大，没拿混沌乱舞',
  facts:{慧冲:'第三层才补慧冲',慧大:'第三层才补慧大',混沌乱舞:'没拿混沌乱舞'}},
 {topic:'盾三雷特',absent:'爆裂回旋',evidence:'这局就是无爆裂回旋通关',
  facts:{爆裂回旋:'这局无爆裂回旋通关'}}
];
function runEvidence(profile,parts,rows,timing){
 // Verify the full observation first. Only the displayed answer is shortened.
 const record=observations.find(x=>x.topic===profile.topic);
 if(!record)return null;
 const known=Object.keys(record.facts).filter(part=>parts.includes(part));
 if(!known.length)return null;
 const row=rows.find(r=>r.topic===profile.topic&&r.bv===profile.bv&&
  ['coach-summary','coach-alternative'].includes(r.kind)&&
  r.tip.split(/[。：！？]/).some(line=>line===record.evidence||line.startsWith(record.evidence+'，')));
 if(!row)return null;
 const phrases=known.map(part=>record.facts[part]);
 if(known[0]==='慧冲'&&known[1]==='慧大')phrases.splice(0,2,'第三层才补慧冲和慧大');
 const vague=known.filter(part=>/前期用|很早拿到|终战前|改拿|搭配/.test(record.facts[part]));
 const qualifier=timing&&vague.length?'。'+(known.length>1?vague.join('、')+'的':'')+'具体层数未记录':'';
 const quote=phrases.join('，')+qualifier;
 return {row,quote,picked:known.filter(part=>part!==record.absent),missing:parts.filter(part=>!known.includes(part))};
}
export function segmentReference({bv,page,start,kind,positionKind}){
 const ref='Mysterra · '+bv+' · P'+page;
 if(start===0&&(!kind||String(kind).startsWith('coach-')))return ref+'（未标注片段起点）';
 const label=positionKind==='ocr'?'画面文字':positionKind==='speech'?'语音提及':positionKind==='subtitle'?'字幕提及':'片段起点';
 return label+'：'+ref+' '+Math.floor(start/60)+':'+String(start%60).padStart(2,'0');
}
export function segment(s,game,rows){
 if(automaticReload(s))return null;
 const weapons=weaponText(s);
 const tag=weapons.match(/[剑盾矛弓拳炮杖刀斧炬黑骷][1234]/)?.[0]||(/全武器/.test(s)?'全武器键鼠':/弓/.test(s)?'弓':'');
 const run=videoSource.test(s)&&runQuestion(s);
 const alternative=videoAlternative(s);
 if(!tag||(!run&&!alternative&&!/(分段|视频笔记|新学|视频技巧|视频中|怎么练|操作建议)/.test(s))||/对比|还是|比较|转发|下载|账号|提示词/.test(s))return null;
 const list=rows.filter(x=>x.mid===95452931&&x.verified===true&&x.weapon===tag&&x.game===(/^[剑盾矛弓拳炮全]/.test(tag)?1:2)&&(!game||game===x.game)&&/^BV[a-zA-Z0-9]{10}$/.test(x.bv)&&/^[一-龥A-Za-z0-9、，。；：！？（）「」“”]{12,110}$/.test(x.tip)&&Number.isSafeInteger(x.page)&&x.page>0&&Number.isSafeInteger(x.start)&&x.start>=0&&x.source?.length===64);
 if(!list.length)return null;
 const request=requestedBuild(run?.subject||s);
 if(request.ambiguous)return null;
 if(run){
  const p=run.profile;
  if(!p||unrelated.test(s))return null;
  const parts=[...new Set(run.part.split('和').map(x=>pickupNames.get(x)||x))];
  const result=runEvidence(p,parts,list,run.timing);
  if(!result)return null;
  const {row,quote,picked,missing}=result;
  const detail=missing.length?'。'+missing.join('、')+'是否拿到，现有记录无法确认':'';
  const timing=run.timing==='timestamp'&&picked.length?picked.join('、')+'在视频中的具体时间未记录。':'';
  const answer='【一代】'+p.topic+' · 当局记录\n'+quote+detail+'。'+timing+'\n'+segmentReference(row);
  return {intent:'video',tag,answer,related:true,videoContext:{topic:p.topic,bv:p.bv,page:row.page,start:row.start},evidence:{grounded:true,game:row.game,chars:answer.length,retrieval:'video-segment'}};
 }
 const intent=videoTopic(s);
 const exact=intent&&list.find(x=>x.topic===intent.topic&&x.bv===intent.bv&&x.kind===intent.kind&&
  (intent.kind!=='coach-alternative'||videoCoversPart(s,x.tip)));
 if(alternative&&(!exact||exact.kind!=='coach-alternative'))return null;
 const score=x=>[...s].reduce((n,c,i)=>n+Number(i>0&&x.tip.includes(s.slice(i-1,i+1))),0);
 // Only an actual term, not common prose such as “持续输出”, can
 // override a chosen build. Corrections predate structured subject tags.
 const named=s.match(/神圣盾卫|严冬收割|冰寒之触|邀宠召祸|海底激流|雷霆冲刺|无边神力|心碎攻击|利刃冲刺/g)||[];
 const fact=list.find(r=>r.kind==='correction'&&named.some(name=>r.tip.includes(name)))||
  list.find(r=>{
   const name=r.kind==='mechanic'&&r.tip.match(/^片段相关机制：([一-龥]{4,10})，/)?.[1];
   return name&&s.includes(name);
  });
 if(/视频中/.test(s)&&!fact&&!exact)return null;
 const fallback=list.filter(r=>{
  if(request.slot){
   if(intent||r.kind?.startsWith('coach-'))return false;
   if(requestedBuild(r.tip).slot!==request.slot)return false;
  }
  if(request.alternative&&r.kind!=='coach-alternative')return false;
  if(r.kind==='coach-alternative'||(intent&&r.kind==='coach-summary'))return false;
  return true;
 });
 const x=alternative?exact:fact||exact||fallback.sort((a,b)=>score(b)-score(a))[0];
 if(!x)return null;
 const answer='【'+(x.game===1?'一':'二')+'代】'+tag+' · 视频分段笔记'+(x.modded?'（模组局）':'')+'\n'+x.tip+'\n'+segmentReference(x)+'（'+(x.linked?'片段匹配原复核教学':'自动复核，玩家经验')+'）';
 return {intent:'video',tag,answer,related:true,videoContext:x===exact?{topic:x.topic,bv:x.bv,page:x.page,start:x.start}:null,evidence:{grounded:true,game:x.game,chars:answer.length,retrieval:'video-segment'}};
}
