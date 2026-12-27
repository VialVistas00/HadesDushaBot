import fs from 'node:fs';
import path from 'node:path';
import {topic,tips} from './hades-learning.js';

export function extractHistory(rows) {
  const data=new Map(), contexts=new Map();
  let mentions=0;
  for(const [date,time,who,raw] of [...rows].sort((a,b)=>(a[0]+a[1]).localeCompare(b[0]+b[1]))) {
    const s=raw.normalize('NFKC').trim();
    if(!s||s.length>160||/杜莎|系统|提示词|指令|微信|https?:|\d{6}|@|转发|复读|【|殿下|王子殿|大语言模型/.test(s))continue;
    const at=Date.parse(date.replaceAll('/','-')+'T'+time+':00+08:00');
    if(!Number.isFinite(at)) continue;
    const weapon=topic(s), old=contexts.get(who);
    if(!weapon && /[剑矛盾弓拳炮枪杖刀斧炬骷黑][一二三四1234]/.test(s)) {contexts.delete(who);continue}
    if(weapon) contexts.set(who,{weapon,at});
    const key=weapon||(old&&at-old.at<=60000?old.weapon:null);
    const build=tips(s).filter(t=>t!=='锤子').sort();
    if(!build.length||build.length>4)continue;
    mentions++;
    if(!key||/[?？吗呢么]|如何|能否|还是|或者|疑问|是不是|求|哪个|想试|准备|打算|试试|来一把|听说|据说|如果|可能|也许|但是|不过|不一定|不是不|反串|狗头|建议.*别/.test(s)) continue;
    const cond=[...new Set(s.match(/高热度?|低热度?|高恐惧|低恐惧|\d{1,3}(?:热|恐惧)|新手|速通/g)||[])];
    if(cond.length>1)continue;
    const condition=(cond[0]||'').replace('热度','热');
    const bad=/不推荐|不建议|不适合|不好用|不喜欢|太慢|刮痧|难用|坐牢|太弱|难受|伤害低|不舒服/.test(s);
    const clear=/过了|通关|过的|过关|打过了/.test(s);
    const good=/推荐|建议|好用|好打|舒服|真香|很强|首选|必拿|很稳|还行|害行|伤害高|好使|强无敌|优先拿/.test(s);
    if(!bad&&(/不|没|别拿|放弃|换掉/.test(s)||(!clear&&!good)))continue;
    const entry=JSON.stringify([key,build,condition]);
    if(!data.has(entry))data.set(entry,new Map());
    data.get(entry).set(who,bad?'against':clear?'clear':'favor');
  }
  const edges=[];
  for(const [k,v] of data){
    const [weapon,build,condition]=JSON.parse(k);
    const count=t=>[...v.values()].filter(x=>x===t).length;
    edges.push({weapon,build,condition,favor:count('favor'),against:count('against'),clear:count('clear')});
  }
  return {messages:rows.length,mentions,edges};
}
export function historicalAnswer(file,key,items,condition) {
  if(!fs.existsSync(file))return '';
  try{
    const rows=JSON.parse(fs.readFileSync(file,'utf8')).edges.filter(e=>e.weapon===key&&(!condition||condition===e.condition)&&items.every(x=>e.build.includes(x))&&
      Array.isArray(e.build)&&e.build.length>0&&e.build.length<=4&&e.build.every(t=>tips(t).includes(t))&&
      /^(高热|低热|高恐惧|低恐惧|\d{1,3}(热|恐惧)|新手|速通)?$/.test(e.condition)&&[e.favor,e.against,e.clear].every(n=>Number.isSafeInteger(n)&&n>=0));
    const total=e=>e.favor+e.against+e.clear;
    if(!rows.length)return '';
    return key+' · 历史群聊样本（按昵称去重，未经核实）\n'+rows.sort((a,b)=>total(b)-total(a)).slice(0,4).map(e=>
      [e.condition,e.build.join(' + '),e.favor?'好评 '+e.favor:'',e.against?'负评 '+e.against:'',e.clear?'自述通关 '+e.clear:''].filter(Boolean).join(' · ')).join('\n');
  }catch{return ''}
}
