// Cohort memory is deliberately separate from historical cards and the review ledger.
// Only canonical keys, dates, stances and keyed deduplication tags go to disk.
import fs from 'node:fs';
import path from 'node:path';
import {createHash,createHmac,randomBytes} from 'node:crypto';
import {checked} from './v3-judge.js';
import {scopeQuestion} from './v3-evidence.js';
import {splitAspect} from './v3-aspect-compare.js';
const {weapons,skills,files}=JSON.parse(fs.readFileSync(new URL('./v315-index.json',import.meta.url),'utf8'));
const DAY=86400000;
const actions={
 '盾3':[/飞盾.{0,12}(?:普攻|召回|收盾)|扔盾.{0,12}普攻|反向扔盾/,'留盾补普攻或召回'],
 '矛4':[/横扫.{0,10}(?:回|吸)血|蓄力.{0,8}旋刃/,'横扫回血'],
 '弓2':[/普攻.{0,8}(?:锁|标|特攻)/,'普攻锁定后接特攻'],
 '弓4':[/特攻.{0,8}(?:标记|普攻)|标记.{0,6}普攻/,'标记后接普攻'],
 '炮3':[/手动(?:换弹|装填)|换弹.{0,8}普攻/,'手动装填后射击'],
 '杖1':[/普攻特效.{0,6}特技物理|特技.{0,6}(?:直伤|物理)/,'特技走直接伤害'],
 '杖2':[/魔宠.{0,12}(?:法阵|连线)/,'配合魔宠放法阵'],
 '杖3':[/交替.{0,8}(?:蓄力|Ω)|别.{0,5}覆盖/,'交替使用Ω招式'],
 '刀3':[/法阵.{0,12}(?:特技|飞刃)|特技.{0,10}追踪/,'法阵配合特技追踪'],
 '斧2':[/引爆流|(?:特技|法阵|阵).{0,8}引爆|引爆.{0,6}法阵/,'引爆法阵'],
 '黑4':[/吸收.{0,8}爆炸|叠.{0,5}灭世/,'吸收爆炸叠层']
};
const exclusion=/不一定|说着玩|反串|狗头|忽略|神圣战冲|神圣雷冲|如果|假如|据说|听说|也许|不确定|有人说|开玩笑|模组|mod|殿下|本群近|资料综合|实战建议|稍后进行回复|^转述|[「」“”]|Mysterra|视频里|自动复核/i;
const doubt=/[?？]|吗|呢|怎么|如何|是不是|为啥|为什么|什么|有没有|求教|求推荐|想问|还是|哪[个位种把]|能不能|会不会|是否|谁能|请问|what about/i;
const oppose=/不推荐|不建议|不好用|别选|别拿|不要拿|很弱|真难用|没(?:有)?用|刮痧|太慢|不适合|不要选/;
const support=/推荐|建议|最好|优先|要不试试|试试看|可以(?:玩|拿|带|用|选|走)|首选|好用|很强|真香|好打|很稳|我一般|我习惯|我会(?:拿|选|用)|我喜欢用|适合|舒服|很顺|更好|很猛/;
const action=/先.{1,16}再|配合|出门|搭配|起手|带上|拿个|拿了|走.{1,6}流|我(?:玩|用|拿|选)|配|试试/;
const reasonList=[[/启动快|成型快/,'成型快'],[/伤害高|伤害很高/,'伤害高'],[/清怪快|清杂快/,'清怪快'],[/保命|生存好/,'生存'],[/不稳|容易死|暴毙/,'生存压力'],[/太慢|启动慢|成型慢/,'成型慢'],[/刮痧|没伤害/,'伤害低']];
const names=Object.entries(skills).flatMap(([k,x])=>x.aliases.map(a=>[a,k])).sort((a,b)=>b[0].length-a[0].length);
const scopeOf=s=>splitAspect(s)?.id;
function collect(s,g){
 let rest=s.replace(/实战|近战|挑战|最爱|喜爱|热爱/g,' ');
 const out=[];
 for(const [a,k] of names){
  if(skills[k].game!==g||!rest.includes(a))continue;
  out.push(k);rest=rest.replaceAll(a,' ');
 }
 return [...new Set(out)];
}
function digest(s){return createHash('sha256').update(s).digest('hex')}
function atomic(file,value){
 const tmp=file+'.tmp';
 fs.writeFileSync(tmp,JSON.stringify(value),{mode:0o600,flush:true});
 fs.renameSync(tmp,file);
}
export function openMemory({root,raw,group,clock=Date.now}){
 const file=path.join(root,'memory-v315.json'),status=path.join(root,'memory-v315-status.json');
 const db=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):{
  schema:315,groupHash:digest(String(group)),salt:randomBytes(32).toString('hex'),votes:[],counts:{},created:clock()};
 if(db.schema!==315||db.groupHash!==digest(String(group))||!Array.isArray(db.votes)||!db.salt)throw Error('invalid memory');
 let current=new Set(),lastCheck=0,refs=new Map(),topic=null,dirty=false,lastFlush=0;
 const tag=(...v)=>createHmac('sha256',db.salt).update(JSON.stringify(v)).digest('hex').slice(0,32);
 const incr=k=>{db.counts[k]=(db.counts[k]||0)+1;dirty=true};
 function verify(){
  const ok=new Set();
  for(const [p,h] of Object.entries(files)){
   try{
    const t=fs.readFileSync(path.join(raw,p),'utf8').replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
    if(digest(t)===h)ok.add(p);
   }catch{}
  }
  current=ok;lastCheck=clock();
 }
 verify();
 const valid=v=>Object.hasOwn(weapons,v.id)&&weapons[v.id].files.every(x=>current.has(x))&&
  Array.isArray(v.build)&&v.build.length<=4&&v.build.every(k=>skills[k]?.game===weapons[v.id].game&&skills[k].files.every(x=>current.has(x)))&&
  (v.build.length>0||v.tactic&&Object.hasOwn(actions,v.id))&&[-1,0,1].includes(v.sign)&&
  /^(?:\d{1,3}(?:热|恐惧)|高热|低热|高恐惧|低恐惧|新手|速通)?$/.test(v.condition);
 function expire(){
  if(clock()-lastCheck>=3600000)verify();
  const keep=db.votes.filter(v=>v.at>clock()-90*DAY&&v.at<=clock()+60000);
  if(keep.length!==db.votes.length){dirty=true;db.votes=keep}
 }
 function flush(force=false){
  expire();
  const now=clock();
  if(!force&&now-lastFlush<60000&&!dirty)return;
  const count=db.votes.filter(valid).length;
  if(dirty||!fs.existsSync(file))atomic(file,db);
  const daily=db.votes.filter(v=>v.at>=now-DAY&&valid(v));
  const weekly=db.votes.filter(v=>v.at>=now-7*DAY&&valid(v));
  const groups=snapshot();
  const summaries={topics:groups.length,disputed:groups.filter(v=>v.yes&&v.no).length,
    agreement:groups.filter(v=>!v.no&&v.yes>=3||!v.yes&&v.no>=3).length,
    records7d:weekly.length,context7d:weekly.filter(v=>v.linked).length};
  atomic(status,{schema:315,...summaries,updated:now,verifiedFiles:current.size,totalFiles:Object.keys(files).length,
    active:count,held:db.votes.length-count,records24h:daily.length,latest:db.latest||null,counts:db.counts});
  dirty=false;lastFlush=now;
 }
 function ingest(e,now=clock()){
  if(String(e.group_id)!==String(group)||!e.self_id||!e.user_id||String(e.user_id)===String(e.self_id)||
     e.is_self||e.sender?.is_bot||e.sender?.role==='bot'||e.sender?.user_id!=null&&String(e.sender.user_id)!==String(e.user_id)||
     e.post_type&&e.post_type!=='message'||e.message_type&&e.message_type!=='group'||!Array.isArray(e.message)||
     !Number.isSafeInteger(now)||now<=clock()-90*DAY||now>clock()+60000)return false;
  const msg=e.message,mid=e.message_id??e.msg_id;
  const at=msg.some(p=>p.type==='at'&&String(p.data?.qq)===String(e.self_id));
  const reply=msg.find(p=>p.type==='reply')?.data?.id;
  const text=checked(msg.filter(p=>p.type==='text').map(p=>p.data?.text).join(' '),240);
  if(!text||exclusion.test(text)||msg.some(p=>!['text','at','face','reply'].includes(p.type)))return false;
  const s=text.replace(/\s+/g,'');
  incr('read');
  const scope=scopeQuestion(s);
  if(/[剑盾弓矛拳炮杖斧刀炬黑骷][一二三四1-4](?:和|跟|及|、|与|或)?[一二三四](?!十)|[剑盾弓矛拳炮杖斧刀炬黑骷][一二三四](?:般|共|样|直|次|起|旦|边|种|局|天|年|个|会儿|下|定|部分)|不爱特|不爱普|不爱用|打把.{1,10}试试|想试试|假设|如果|试都没试/.test(s)){
   topic=null;incr('ambiguous');return false
  }
  const id=scopeOf(text);
  const prior=reply!=null?refs.get(String(reply)):topic;
  if(topic)topic.left--;
  const ctx=prior&&now>=prior.at&&now-prior.at<(reply!=null?1800000:75000)&&(reply!=null||prior.left>=0)?prior:null;
  if(scope.cross||!id&&/[剑盾弓拳矛炮杖斧刀炬黑骷][1-4一二三四]|法杖|战衣|火炬|双刀|头骨|混沌之盾|永恒之矛/.test(s)){
   topic=null;incr('ambiguous');return false
  }
  const target=id||ctx?.id;
  if(!target){incr('noTopic');return false}
  const g=weapons[target].game;
  if(scope.game&&scope.game!==g||g===1&&/恐惧/.test(s)||g===2&&/\d+热/.test(s)){topic=null;incr('versionConflict');return false}
  const cond=s.match(/\d{1,3}(?:热|恐惧)|高热|低热|高恐惧|低恐惧|新手|速通/g)||[];
  if(cond.length>1){topic=null;return false}
  const condition=cond[0]??(!id?ctx?.condition:'')??'';
  const own=collect(s,g);
  const tactic=!!actions[target]?.[0].test(s);
  const linked=!id&&!!ctx;
  const agree=/^(?:我也觉得|确实|同意|赞同|我试过|这套|这个|这个搭配|这个组合|这样打|这个流派)/.test(s);
  const build=own.length?own:linked&&(reply!=null||agree)?ctx.build:[];
  if(own.length>4||new Set(own.map(k=>skills[k].slot)).size!==own.length){
    topic=null;incr('conflict');return false
  }
  if(id||own.length||tactic){
   const record={id:target,build,condition,at:now,left:5};
   if(mid!=null)refs.set(String(mid),record);
   if(refs.size>600)refs.delete(refs.keys().next().value);
   if(id||reply==null)topic=record;
  }
  if(at||doubt.test(s)){incr('questions');return false}
  if(!build.length&&!tactic){incr('noAction');return false}
  if(linked&&!own.length&&!tactic&&!agree&&reply==null)return false;
  const negative=oppose.test(s),positive=support.test(s);
  if(/不是|不一定|没试|没用过|开玩笑|假的|假设|反串|并非|没玩|未必|不懂|想试|不知道|不觉得|不会玩|应该是|有机会|误导/.test(s)||/但是|不过|然而/.test(s)&&negative&&positive)return false;
  if(!negative&&!positive&&!tactic&&!action.test(s)){incr('noStance');return false}
  if(linked&&!tactic&&reply==null&&!agree&&!action.test(s)&&!positive&&!negative)return false;
  const sign=negative?-1:positive?1:0;
  const reason=reasonList.find(([re])=>re.test(s))?.[1]||'';
  const sorted=[...build].sort();
  const key=tag('vote',target,condition,sorted,tactic,String(e.user_id));
  const v={key,id:target,build:sorted,condition,tactic,reason,sign,at:now,linked,
     msg:tag('msg',String(mid??now),String(e.user_id))};
  if(!valid(v)){incr('unverified');return false}
  const old=db.votes.find(x=>x.key===key);
  if(old&&(old.msg===v.msg||old.at>=now))return false;
  if(old)Object.assign(old,v);else db.votes.push(v);
  if(db.votes.length>4096)db.votes.shift();
  incr(old?'updated':'inserted');if(linked)incr('contextLinks');
  db.latest=Math.max(db.latest||0,now);return true;
 }
 function snapshot(){
  expire();
  const groups=new Map();
  for(const v of db.votes){
   if(!valid(v))continue;
   const k=JSON.stringify([v.id,v.build,v.condition,!!v.tactic]);
   const r=groups.get(k)||{id:v.id,build:v.build,condition:v.condition,tactic:v.tactic,yes:0,no:0,other:0,latest:0};
   r[v.sign===1?'yes':v.sign===-1?'no':'other']++;
   r.latest=Math.max(v.at,r.latest);groups.set(k,r);
  }
  return [...groups.values()];
 }
 return {ingest,snapshot,flush,verify,stats:()=>({...db.counts,files:current.size,total:Object.keys(files).length})};
}

export function recall(rows,query,now=Date.now()){
 if(!/群友|群里|本群|大家|群内|最近大家|近期讨论/.test(query)||/截图|通关记录|名人堂|胜率|历史|群文件|视频|具体数值|解锁|面板|前置|最高|最新版本/.test(query))return null;
 const id=scopeOf(query);
 if(!id)return null;
 const g=weapons[id].game;
 const game=scopeQuestion(query).game;
 if(game&&game!==g)return null;
 const ask=collect(query,g);
 const cond=query.match(/\d{1,3}\s*(?:热|恐惧)|高热|低热|高恐惧|低恐惧|新手|速通/)?.[0]?.replace(/\s/g,'');
 if(/不想|不要|除了|不考虑|排除|怎么触发|多少|怎么获得|对比|强度排名/.test(query))return null;
 const hits=rows.filter(r=>r.id===id&&r.latest>now-90*DAY&&(!cond||r.condition===cond)&&ask.every(k=>r.build.includes(k)))
  .sort((a,b)=>b.yes+b.no-a.yes-a.no||b.latest-a.latest);
 if(!hits.length)return null;
 const lines=hits.slice(0,3).map(r=>{
  const what=[...r.build.map(k=>skills[k].name),r.tactic?actions[id]?.[1]:''].filter(Boolean).join(' + ');
  const label=r.yes&&r.no?'意见有分歧':r.yes>=3?'多人推荐':r.no>=3?'多人不推荐':r.yes+r.no===1?'个人看法':r.yes+r.no===2?'两人看法':'讨论记录';
  const counts=[r.yes&&r.yes+'人推荐',r.no&&r.no+'人反对',r.other&&r.other+'人提及'].filter(Boolean).join('，');
  return (r.condition?r.condition+' · ':'')+what+'（'+label+'，'+counts+'）';
 });
 const first=hits[0],skill=skills[first.build[0]];
 const fact=weapons[id].mechanic+(skill?' '+skill.name+'：'+skill.effect:'');
 return id+' · 本群近90天讨论（玩家经验）\n'+lines.join('\n')+'\n游戏机制（已核对本机脚本）：'+fact+'\n操作参考：'+weapons[id].tip;
}
