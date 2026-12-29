import { duoAnswer,deferredDuo } from './v3-duo.js';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';

const compact=s=>String(s).normalize('NFKC').toLowerCase().replace(/[\s，,、·。?？!！「」《》：:]/gu,'');
const version=/(?:哈迪斯|黑帝斯|哈|hades)\s*(ii(?![a-z])|i(?![a-z])|[12一二])(?:代)?|(?:第)?([一二12])代/gi;
export function scopeQuestion(s){
  const seen=new Set();
  const raw=s.normalize('NFKC').replace(version,(_,a,b)=>{
    const g=/^(ii|二|2)$/i.test(a||b)?2:1;
    seen.add(g);return (g===2?'二代':'一代');
  });
  return {game:seen.size===1?[...seen][0]:0,cross:seen.size>1,query:raw};
}
export function constrainAnswer(s,game){
  if(!game)return s;
  const parts=String(s).split(/(?=【[一二]代】)/u).filter(x=>x.trim());
  if(parts.length>1&&parts.every(x=>/^【[一二]代】/.test(x))) {
    const hit=parts.filter(x=>x.startsWith(game===1?'【一代】':'【二代】'));
    if(hit.length)return hit.join('').trim();
  }
  return s;
}

// Only anchored patterns are permitted. A name occurring in an unrelated
// sentence, a comparison or a usage question is never enough to assert a fact.
const patterns=[
  ['bond',/^(.{2,35}?)(?:的)?(?:怎么解心锁|心锁怎么解|锁心怎么解|好感度?怎么解锁|怎么解锁好感度?|好感度?攻略|好感度?|怎么送仙酒|送仙酒|羁绊怎么解锁|伴偶怎么拿)$/],
  ['surface',/^(.{2,35}?)(?:怎么解开|怎么解除|怎么解锁|需要什么材料|如何解锁|怎么解决|怎么办|怎么做)$/],
  ['insufficient',/^(.{2,35}?)(?:最早是在哪个补丁加入的|是什么时候加入的|哪一版加入的|发布日期)$/],
  ['weapon',/^(.{2,35}?)(?:有哪些专属和互斥强化|的?专属锤子|的?互斥强化|的?锤子互斥)$/],
  ['duo',/^(.{2,35}?)(?:双重祝福|双重)?(?:的?前置(?:条件)?(?:是什么|有哪些)?|怎么出|怎么拿到|如何触发)$/],
  ['cost',/^(.{2,35}?)(?:升满|升到满级|满级|升到五级|升级|升满级)(?:总共|一共)?(?:要|需要|消耗)?(?:多少|几滴)(?:滴)?(?:泰坦之?血|血)$/],
  ['cost',/^(.{2,35}?)(?:需要哪些材料|要什么材料|解锁材料)$/],
  ['identity',/^(.{2,35}?)(?:指哪个形态|是哪个形态|是哪把武器|是啥|是什么形态)$/],
  ['unlock',/^(.{2,35}?)(?:的?解锁条件(?:是什么)?|如何解锁|怎么解锁|如何开启|怎么开启|怎么开)$/],
  ['number',/^(.{2,35}?)(?:的)?(?:反弹窗口|反弹时间|反弹|初始冲刺伤害|各品质伤害|初始伤害|伤害|持续时间|持续)(?:是)?(?:为多少|多少秒|多少|几秒|持续多久|多久)?$/],
  ['effect',/^(.{2,35}?)(?:的?效果(?:是什么|如何)|有什么效果|效果|有什么用|有啥用|是什么效果|效果是啥|的作用是什么|作用|怎么生效)$/],
  ['relock',/^(.{2,35}?)(?:怎么又锁了|为什么又锁了)$/]
];
function duoGateLines(sources){
 if(!Array.isArray(sources))return;
 for(const source of sources){
  if(typeof source!=='string')continue;
  const m=source.match(/^hades2\/Scripts\/TraitData\.lua:([1-9]\d{0,4})-([1-9]\d{0,4})$/);
  if(m&&Number(m[1])<=Number(m[2]))return [Number(m[1]),Number(m[2])];
 }
}
// Parse only the data literals used by the local snapshot. Unknown syntax
// disables precise citations; the reader never executes Lua.
function verifiedGateRanges(cards,lua){
 const lines=lua.replace(/--\[(=*)\[[\s\S]*?\]\1\]/g,s=>s.replace(/[^\n]/g,' '))
  .split(/\r?\n/).map(s=>s.replace(/--.*$/,'').trim());
 const linked=new Map(),names=new Map(),ranges=new Map();
 // A readable snapshot requires positive evidence. A missing snapshot
 // retains card-only lookup, without inventing script positions.
 for(const r of cards){
  if(r.game!=='hades2')continue;
  if(r.intent==='effect'&&r.names?.[0])names.set(r.id,r.names[0]);
  if(r.intent==='duo')ranges.set(r,null);
 }
 const entries=lines.flatMap((line,i)=>line?[{line,n:i+1}]:[]);
 function fields(table){
  const out=new Map();
  const starts=entries.flatMap(({line},i)=>line.replace(/\s/g,'')===table+'='?[i]:[]);
  if(starts.length!==1||entries[starts[0]+1]?.line!=='{')return out;
  let depth=1;
  for(let i=starts[0]+2;i<entries.length;i++){
   const line=entries[i].line;
   const key=depth===1&&line.match(/^(\w+)\s*=/)?.[1];
   if(key)out.set(key,out.has(key)?null:i);
   const code=line.replace(/"(?:\\.|[^"\\])*"/g,'');
   depth+=(code.match(/\{/g)||[]).length-(code.match(/\}/g)||[]).length;
   if(depth===0)return out;
   if(depth<0)break;
  }
  return new Map();
 }
 const gates=fields('TraitRequirements');
 for(const [key,i] of fields('LinkedTraitData')){
  if(i==null)continue;
  const match=entries[i].line.match(/^\w+\s*=\s*(\{.*\}),?$/);
  if(match)linked.set(key,match[1]);
 }
 function parseGroup(line){
  const value=line.replace(/,$/,'').trim();
  const ref=value.match(/^LinkedTraitData\.(\w+)$/);
  const group=ref?linked.get(ref[1]):value;
  if(!group||!/^\{\s*"\w+"(?:\s*,\s*"\w+")*\s*,?\s*\}$/.test(group))return null;
  const mapped=[...group.matchAll(/"(\w+)"/g)].map(m=>names.get(m[1]));
  return mapped.every(Boolean)?mapped:null;
 }
 for(const r of cards){
  if(r.game!=='hades2'||r.intent!=='duo'||!Array.isArray(r.groups)||r.groups.length<2)continue;
  const range=duoGateLines(r.sources);
  if(!range)continue;
  const start=gates.get(r.id);
  if(start==null)continue;
  const end=start+r.groups.length+5;
  if(end>=entries.length)continue;
  const block=entries.slice(start,end+1).map(x=>x.line);
  if(block[0].match(/^(\w+)\s*=$/)?.[1]!==r.id||block[1]!=='{'||
     !/^OneFromEachSet\s*=$/.test(block[2])||block[3]!=='{'||
     !block.slice(-2).every(s=>/^},?$/.test(s)))continue;
  const groups=block.slice(4,-2).map(parseGroup);
  if(groups.every(Boolean)&&JSON.stringify(groups)===JSON.stringify(r.groups))ranges.set(r,[entries[start].n,entries[end].n]);
 }
 return ranges;
}
export function createEvidence(cards,deferred=[],ranges=new Map()){
  const index=new Map(),banned=new Set(deferred.filter(x=>x.status==='deferred').map(x=>compact(x.name)));
  const aspects=cards.filter(r=>r.intent==='weapon'&&r.sources?.length&&r.names?.length);
  const allNames=new Map();
  let size=0;
  for(const r of cards){
    if(!['hades1','hades2'].includes(r?.game)||!r.answer||!r.sources?.length||!Array.isArray(r.names))continue;
    const g=r.game==='hades1'?1:2;
    for(const name of new Set(r.names.map(compact))){
      if(name.length<2||banned.has(name))continue;
      if(name.length>=3&&/^[一-龥a-z0-9]+$/.test(name)){
        const list=allNames.get(name)||new Set();
        list.add(r.names[0]);allNames.set(name,list);
      }
      const key=r.intent+'|'+name;
      const row={game:g,name:r.names[0],answer:r.answer,intent:r.intent};
      if(g===2&&r.intent==='duo')row.gateCard=r;
      if(!index.has(key))index.set(key,[]);
      index.get(key).push(row);
    }
    size++;
  }
  function identify(s){
    const q=compact(s);
    const hits=[];
    for(const [name,canonical] of allNames){
      if(canonical.size===1&&q.includes(name))hits.push([name,[...canonical][0]]);
    }
    const longest=hits.filter(([n])=>!hits.some(([m])=>m!==n&&m.includes(n)));
    return [...new Set(longest.map(([,v])=>v))].slice(0,3);
  }
  function exact(s){
    if(/哪(?:一)?代.{0,6}(热度|恐惧).{0,6}(?:最高|更高|上限)|热度和恐惧能(?:直接)?比较吗/.test(s)){
      const answer='一代用热度，二代用恐惧，两套限制和计分方式不同，不能直接用数字比难度。如果要查实战记录，可以问“一代最高热度战绩”或“二代最高恐惧战绩”。';
      return {tag:'热度 恐惧',intent:'comparison',answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'difficulty-systems'}};
    }
    const scope=scopeQuestion(s);
    if(scope.cross){
      const raw=compact(scope.query);
      const cross=raw.replace(/一代|二代|哈迪斯/g,'');
      const ending=/(?:的)?(?:效果|伤害|数值|机制|作用)?(?:一样吗|区别|有什么不同|有何区别|有什么区别|区别是什么|不同点是什么)$/;
      if(!ending.test(cross))return null;
      const body=cross.replace(ending,'');
      const prefix=/^(?:一代|二代)(?:和|与|跟|相比|对比)(?:一代|二代)的?/;
      const match=prefix.test(raw)
        ?raw.replace(prefix,'').replace(ending,'').match(/^(.{2,16})$/)
        :body.match(/^(.{2,16}?)(?:和|与|跟|相比|对比)(.{0,16})$/);
      if(!match||match[2]&&match[2]!==match[1])return null;
      const kind=/伤害|数值/.test(cross)?'number':'effect';
      const pair=index.get(kind+'|'+match[1])||[];
      if(pair.length!==2||pair[0].game===pair[1].game)return null;
      const answer=[...pair].sort((a,b)=>a.game-b.game).map(r=>'【'+(r.game===1?'一':'二')+'代】'+r.answer).join('\n');
      return {tag:pair[0].name,intent:kind,answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'cards-v5-comparison'}};
    }
    let q=compact(scope.query).replace(/^(?:请问|查一下|帮我查|请教|想问一下)?(?:一代|二代)?/,'');
    if(scope.game)q=q.replace(/^的/,'');
    q=q.replace(/^(?:请问|请教|帮我查一下|新手问下)/,'').replace(/[呀呢啊嘛]$/,'');
    if(/^(?:雅典娜的?|慧神)?神圣冲刺(?:能反弹|反弹)?(?:几秒|持续几秒|多久|持续多久|反弹窗是多少秒)$/.test(q)){
      q='神圣冲刺反弹持续多久';
    }
    if(!/名人堂|截图|哪个更|对比|比较|攻略|群文件|资料|旧版/.test(q)){
      if(scope.game!==1){
        if(/^(?:哈迪斯)?(?:怎么|如何|咋|怎样)(?:去|到|上|进入)地表(?:路线)?$|^地表(?:路线)?(?:怎么去|怎么走|上不去|怎么上|进不去)$/.test(q))q='地表怎么解锁';
        if(/^地表(?:为啥|为什么)?(?:持续|一直)?(?:扣血|掉血|掉生命|流血)(?:怎么办|怎么解决|怎么解除)?$/.test(q))q='地表掉血怎么办';
        if(/^(?:打完|击败)(?:堤丰|提丰)地表(?:又|重新)锁了$/.test(q))q='地表路线为什么又锁了';
      }
      if(/能出|不能出|能不能|能拿|不能拿|互斥|冲突|兼容|能选|不出|可以出|同时选|搭配吗/.test(q)&&!/有哪些|专属和互斥/.test(q)){
        const matches=[];
        for(const r of aspects){
          const g=r.game==='hades1'?1:2;
          if(scope.game&&scope.game!==g)continue;
          const names=r.names.map(compact).filter(n=>n.length>=2&&q.includes(n));
          if(!names.length)continue;
          for(const field of ['blocked','requires'])for(const item of r[field]||[]){
            if(!q.includes(compact(item)))continue;
            const type=field==='blocked'?'不能同时选，游戏配置明确互斥':'可用，这是该形态的专属联动，仍需满足其他前置';
            const tag=r.names[0]+' '+item;
            const answer='【'+(g===1?'一代':'二代')+'】'+type+'：'+r.names[0]+'与「'+item+'」。';
            matches.push({tag,intent:'weapon',answer,related:true,evidence:{game:g,chars:answer.length,grounded:true,retrieval:'cards-v5-compatibility'}});
          }
        }
        if(matches.length===1)return matches[0];
      }
    }
    // Hades 1: TraitData.lua 20267–20320, Powers.lua 7–11 and
    // HelpText.zh-CN.sjson 2828–2840. Only the two endpoints are asserted.
    if(scope.game!==2&&/^(?:剑二|剑2|涅墨西斯形态|涅墨西斯剑)(?:的|满级|普攻|特攻后)*(?:暴击率|暴击概率|暴击几率|暴击持续)(?:是|有|加|为)?(?:多少|几点|几秒|多久)?$/.test(q)){
      const answer='【一代】剑2（涅墨西斯）用特攻后，接下来的 3 秒内普攻获得额外暴击率，一级加 15%，满级加 30%。';
      return {tag:'剑2 暴击',intent:'number',related:true,answer,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'verified-trait'}};
    }
    for(const [intent,re] of patterns){
      const m=q.match(re);if(!m)continue;
      const name=m[1];
      if(banned.has(name))return null;
      const bucket=intent==='insufficient'?['effect','identity','weapon']:[intent];
      for(const kind of bucket){
        const rows=(index.get(kind+'|'+name)||[]).filter(r=>!scope.game||r.game===scope.game);
        if(!rows.length)continue;
        if(new Set(rows.map(r=>r.game)).size!==rows.length)return null;
        const tag=rows.map(r=>r.name).join('/').slice(0,55);
        const gateCard=rows.find(r=>r.gateCard)?.gateCard;
        const citation=gateCard?ranges.get(gateCard):undefined;
        if(citation===null)return {tag,intent:'duo',related:true,gateConflict:true,
          gap:'二代「'+tag+'」前置未通过本机脚本复核，暂不引用旧条件。'};
        if(intent==='insufficient')return {insufficient:true,tag,intent};
        if(kind==='number'&&/持续|秒|多久|窗口/.test(q)&&!rows.every(r=>/秒/.test(r.answer))){
          if(!scope.game&&rows.some(r=>/秒/.test(r.answer))){
            const answer=rows.map(r=>'【'+(r.game===1?'一':'二')+'代】'+(/秒/.test(r.answer)?r.answer:'现有资料未列出持续时间。')).join('\n');
            return {tag,intent,answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'cards-v5-comparison'}};
          }
          return {insufficient:true,tag,intent};
        }
        const answer=rows.map(r=>'【'+(r.game===1?'一代':'二代')+'】'+r.answer).join('\n');
        return {tag,intent,answer,related:true,evidence:{game:scope.game||undefined,chars:answer.length,grounded:true,retrieval:'cards-v5-exact',intent,
          ...(rows.length===1&&citation?{gateLines:[...citation]}:{})}};
      }
    }
    if(/旧版|抢先|资料|攻略|群友|群文件|历史|改动|加入|版本|补丁|名人堂|战绩|截图/.test(q))return null;
    const duo=duoAnswer(s,cards,ranges);
    if(!duo)return null;
    if(duo.gap)return duo;
    const names=Array.from(duo.answer.matchAll(/「([^」]{2,15})」/g),m=>m[1]);
    return {...duo,tag:names.slice(0,2).join(' ')||'双重祝福'};
  }
  return {size,exact,identify};
}
function liveGateRanges(cards,file,history){
 const relevant=cards.filter(r=>r.game==='hades2'&&['effect','duo'].includes(r.intent));
 let stamp=null,snapshot=null;
 function fingerprint(){
  const s=fs.statSync(file,{bigint:true});
  return [s.dev,s.ino,s.size,s.mtimeNs,s.ctimeNs].join(':');
 }
 function refresh(){
  let before;
  try{
   before=fingerprint();
   history.observed=true;
   if(before===stamp)return;
   const text=fs.readFileSync(file,'utf8');
   if(before===fingerprint()){
    snapshot=verifiedGateRanges(relevant,text);
    stamp=before;
    return;
   }
  }catch(error){
   if(!error.code)throw error;
   if(error.code!=='ENOENT'&&error.code!=='ENOTDIR')history.observed=true;
  }
  // Card-only installations are supported. Once the source has been
  // observed, losing access must never re-enable a previously rejected card.
  snapshot=null;
  stamp=null;
 }
 refresh();
 return {get(card){
  if(card.game!=='hades2'||card.intent!=='duo')return;
  refresh();
  return history.observed?snapshot?.get(card)??null:undefined;
 }};
}
function stamp(file){
 const s=fs.statSync(file,{bigint:true});
 return [s.dev,s.ino,s.size,s.mtimeNs,s.ctimeNs].join(':');
}
function auditedSnapshot(cards,audit,lua,history){
 const rules=audit.filter(x=>x.status==='deferred');
 const matches=(c,r)=>(!r.game||r.game===c.game)&&
  (r.id&&c.id?r.id===c.id:c.names.some(n=>compact(n)===compact(r.name)));
 const allowed=cards.filter(c=>!rules.some(r=>matches(c,r)));
 const index=createEvidence(allowed,[],liveGateRanges(allowed,lua,history));
 const labels=new Map();
 for(const card of cards){
  if(!card.game||!card.id)continue;
  const key=card.game+'/'+card.id;
  labels.set(key,new Set([...(labels.get(key)||[]),...card.names]));
 }
 const names=rules.map(rule=>{
  const key=rule.game+'/'+rule.id;
  const aliases=Array.isArray(rule.aliases)?rule.aliases.filter(n=>typeof n==='string'):[];
  const all=new Set([rule.name,...aliases,...(labels.get(key)||[]),...(history.labels?.get(key)||[])]);
  if(rule.game&&rule.id)labels.set(key,all);
  else for(const c of cards)if(matches(c,rule))for(const name of c.names)all.add(name);
  return {game:rule.game,id:rule.id,names:[...all],intent:deferredDuo(rule.id,rule.game)?'duo':'review'};
 });
 function hold(question){
  if(!names.length)return null;
  const text=compact(question);
  const {game}=scopeQuestion(question);
  function mentioned(name){
   const term=compact(name);
   if(term.length<2||!text.includes(term))return false;
   if(term.length>2)return true;
   // A short talent name such as 警觉 is also ordinary Chinese prose.
   const rest=compact(scopeQuestion(question).query).replace(/^(?:一代|二代|请问|查资料|查一下|祝福|技能|天赋|魔宠|阿卡那|卡牌)+/,'');
   return rest===term||rest.startsWith(term)&&/^(?:的)?(?:怎么|如何|什么|是|有|能|前置|效果|伤害|数值|解锁|几级|升级|机制|条件|作用)/.test(rest.slice(term.length));
  }
  let target=names.find(c=>(!game||!c.game||c.game==='hades'+game)&&c.names.some(mentioned));
  if(!target)target=names.find(r=>r.intent==='duo'&&(!game||r.game==='hades'+game)&&deferredDuo(r.id,r.game,text));
  if(!target||(!game&&!/前置|祝福|效果|怎么出|怎么拿|怎么刷|条件|技能|强化|双重|面板|伤害|解锁/.test(text)))return null;
  const tag=/^[一-龥]{2,20}$/.test(target.names[0])?target.names[0]:'该条目';
  return {tag,intent:target.intent||'review',related:true,deferred:true,
   gateConflict:target.game==='hades2'&&target.intent==='duo',
   gap:'「'+tag+'」的资料仍待复核，暂不引用之前的结论。'};
 }
 return {...index,labels,hold,exact:q=>hold(q)||index.exact(q)};
}
export function loadEvidence(dir){
 if(!dir)return null;
 const files=['cards.json','dynamic_audit.json','evidence-generation.json'].map(f=>path.resolve(dir,f));
 const lua=path.resolve(dir,'../raw/hades2/Scripts/TraitData.lua');
 const history={observed:false};
 let current,accepted,invalid,managed=false;
 function signature(){
  let marker;
  try{marker=stamp(files[2]);managed=true}
  catch(err){if(err.code!=='ENOENT'||managed)throw err}
  return [stamp(files[0]),stamp(files[1]),marker];
 }
 function refresh(){
  let sig;
  try{
   sig=signature();
   const key=sig.join('|');
   if(accepted?.join('|')===key)return current;
   if(invalid===key)return null;
   // Legacy builds have no digest manifest. Require both files to have
   // changed before switching a running instance to a new generation.
   if(!managed&&accepted&&(sig[0]===accepted[0]||sig[1]===accepted[1]))return null;
   const raw=files.slice(0,2).map(f=>fs.readFileSync(f));
   const parse=bytes=>JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/,''));
   if(managed){
    const manifest=parse(fs.readFileSync(files[2]));
    for(const [i,bytes] of raw.entries()){
     if(manifest[path.basename(files[i])]!==createHash('sha256').update(bytes).digest('hex')){
      invalid=key;return null;
     }
    }
   }
   const [cards,audit]=raw.map(parse);
   if(!Array.isArray(cards)||!cards.length||!Array.isArray(audit)||
      audit.some(x=>!x||typeof x.name!=='string'||typeof x.status!=='string'))throw new TypeError('invalid evidence files');
   const next=auditedSnapshot(cards,audit,lua,history);
   if(signature().join('|')!==key)return null;
   history.labels=next.labels;current=next;accepted=sig;invalid=null;
   return current;
  }catch(err){
   if(!current&&!managed)throw err;
   if(sig&&(err instanceof SyntaxError||err instanceof TypeError))invalid=sig.join('|');
   return null;
  }
 }
 refresh();
 return {
  get size(){return refresh()?.size??0},
  hold(text){return refresh()?.hold(text)??null},
  identify(text){return refresh()?.identify(text)??[]},
  exact(text){
   const active=refresh();
   if(active)return active.exact(text);
   const old=current?.exact(text)??(/双重|前置/.test(text)?{tag:'双重祝福',intent:'duo'}:null);
   return old?{tag:old.tag,intent:old.intent,related:true,gateConflict:old.intent==='duo',
    gap:'本地知识卡和复核记录暂未同步，暂时无法核实这条资料。'}:null;
  }
 };
}
