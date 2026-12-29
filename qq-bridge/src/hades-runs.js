import {summarizePatterns} from './v3-patterns.js';
import {applyBackfill} from './v31-vision.js';
import {hudNames,cardLine} from './v31-panels.js';
import fs from 'node:fs';
import {normalizeDifficulty} from './v3-intent.js';
import path from 'node:path';

export function loadRuns(root,group) {
  const runs=mergeHall(readRuns(path.join(root,'runs-'+group+'.json')),path.join(root,'hall-'+group+'.json'));
  applyBackfill(root,runs);
  runs.forEach(hudNames(root));
  return runs;
}

function readRuns(file,field='runs'){
  if(!fs.existsSync(file))return [];
  try {
    const obj=JSON.parse(fs.readFileSync(file,'utf8'));
    const schema=obj.schema,runs=obj[field];
    if(schema!==25||!Array.isArray(runs)||runs.length>10000)return [];
    return runs.filter(r=>[1,2].includes(r.game)&&
      (r.level===null||Number.isInteger(r.level)&&r.level>=0&&r.level<=100)&&
      ['weapon','aspect','boons','pact','mirror','time'].every(k=>typeof r[k]==='string'&&r[k].length<=180&&
      !/[@<>\[\]\r\n]|\d{5}|https?:|密码|提示词|微信|指令|忽略前/.test(r[k]))&&
      (!r.time||/^\d{1,3}:[0-5]\d\.\d{2}$/.test(r.time)));
  }catch{return []}
}
function mergeHall(base,file) {
  for(const row of [...readRuns(file,'enrich'),...readRuns(file)]) {
    const prior=row.time && base.find(x=>x.game===row.game && x.level===row.level && x.time===row.time &&
      (!row.weapon||!x.weapon||x.weapon===row.weapon));
    const entry=prior||row;
    if(prior&&prior.aspect.length<2&&row.aspect)entry.aspect=row.aspect;
    if(prior)for(const field of ['weapon','aspect','boons','mirror','pact'])entry[field] ||= row[field];
    if(['seeded','unseeded'].includes(row.seed))entry.seed=row.seed;
    entry.hall=true;
    if(!prior)base.push(entry);
  }
  return base;
}
const aliases={'雷特攻':'雷霆乱舞','雷普攻':'闪电攻击','冰普攻':'冰霜攻击','爱特攻':'心碎乱舞','爱普攻':'心碎攻击','酒特攻':'醉酒乱舞','战冲刺':'利刃冲刺','慧冲刺':'神圣冲刺','慧特攻':'神圣乱舞','慧普攻':'神圣攻击'};
export function queryRuns(runs,text,weapon,items=[]) {
  if(!runs.length)return null;
  text=normalizeDifficulty(text);
  const group2=text.match(/法杖|女巫杖|双刀|双刃(?!击剑)|月石斧|黑甲|战衣|头骨|火炬|火把/)?.[0];
  const form2={'女巫杖':'杖','法杖':'杖','双刀':'刀','双刃':'刀','月石斧':'斧','黑甲':'黑','战衣':'黑','头骨':'骷','火炬':'炬','火把':'炬'}[group2];
  if((!weapon||text.replace(/\s+/g,'').includes(weapon))&&text.match(/[剑弓矛盾拳炮杖刀斧炬黑骷]\s+\d{1,2}(?:热|恐惧)/)&&!text.match(/[剑弓矛盾拳炮杖刀斧炬黑骷][一二三四1-4]\s+\d{1,2}(?:热|恐惧)/))weapon=null;
  if(form2&&weapon===group2)weapon=null;

  if(weapon&&/最常见|常用祝福|最常用|常见组合|胜率|通关率|最常拿/.test(text)&&!/名人堂|截图|战绩|通关样本/.test(text))text+=' 通关样本';
  const explicit=/图里.{0,18}胜率|样本|这批图|这些图|名人堂|新图|自动收录|通关图|结算图|截图|战绩|通关记录|通关案例|通关配置|实战案例|通关样本|(?:群友|群里).*(?:打过|镜子|契约|通关)|有.*通关/.test(text);
  if(!explicit&&!(weapon&&/\d+\s*(?:热|恐惧)/.test(text)&&/怎么玩|怎么配|怎么打|怎么点|怎么选|带什么|拿什么|祝福|配装/.test(text)))return null;
  const game=/(?:哈迪斯|哈|黑帝斯|hades)\s*(?:2|二|II)|恐惧|阿卡那|悟性|奥术卡/i.test(text)?2:
    /(?:哈迪斯|哈|黑帝斯|hades)\s*(?:1|一|I)|热|镜子|契约/i.test(text)?1:0;
  const lv=(weapon?text.replace(weapon,''):text).match(/(\d{1,3})\s*(?:热|恐惧)/);
  const min=/以上|至少|及以上|不低于/.test(text);
  const upper=/以下|至多|以内|不高于/.test(text);
  const bounds=(weapon?text.replace(weapon,''):text).match(/(\d{1,3})\s*(?:热|恐惧)?\s*(?:到|至|~|-|～)\s*(\d{1,3})\s*(?:热|恐惧)/);
  const meets=r=>!lv||r.level!=null&&(bounds?r.level>=Number(bounds[1])&&r.level<=Number(bounds[2]):min?r.level>=Number(lv[1]):upper?r.level<=Number(lv[1]):r.level===Number(lv[1]));
  const maximum=/最高热|最高恐惧|最高多少/.test(text);
  const speed=/最快|最短|速通/.test(text);
  const wantMirror=/镜子|夜之圣镜/.test(text), wantPact=/契约|惩罚|誓约|热度配置/.test(text);
  const wantArcana=/阿卡[那纳]|悟性|卡牌|奥术|哪[些张]牌|什么牌/.test(text);
  if(game===2&&wantMirror)return '图库中没有符合条件的记录。夜之圣镜是一代系统，二代可查恐惧、誓约或卡牌。';
  const aspect=runs.map(r=>r.aspect).find(t=>t.length>=3&&text.includes(t));
  const family=form2||(!weapon&&text.match(/(?:^|哈[一二12]|群友|群里|用|的|看|名人堂|\s)\s*([剑弓矛盾拳炮])\s*(?:的|通关|截图|打过|有|\d+热|战绩|最快|名人堂|统计|$)/)?.[1]);
  const seed=/unseeded|随机种子|非固定种子/i.test(text)?'unseeded':/seeded|固定种子/i.test(text)?'seeded':'';
  const matchingRuns=runs.filter(r=>(!/名人堂/.test(text)||r.hall)&&(!/自动收录|新图/.test(text)||r.auto)&&(!seed||r.seed===seed)&&(!game||r.game===game)&&(!weapon||r.weapon===weapon)&&
    (!family||r.weapon.startsWith(family)||r.aspect===family||form2&&r.aspect.includes(group2))&&(!aspect||r.aspect===aspect)&&
    meets(r)&&
    (!maximum||r.level!==null)&&(!speed||r.time)&&
    items.filter(x=>x!=='锤子').every(x=>r.boons.includes(aliases[x]||x)||r.iconBoons?.split('、').includes(aliases[x]||x)));
  const matches=matchingRuns.filter(r=>(!wantMirror||r.mirror)&&(!wantPact||r.pact)&&(!wantArcana||r.arcana||r.activeCards));
  const patterns=summarizePatterns(matches,text,{weapon,game,seed});
  if(patterns)return patterns;
  if(!matches.length&&matchingRuns.length){
    const missing=[wantMirror?'镜子':'',wantPact?'契约或誓约':'',wantArcana?'阿卡那':''].filter(Boolean).join('和');
    return '有 '+matchingRuns.length+' 局难度与武器匹配，但没有辨清'+missing+'配置，不能从通关记录反推点法。';
  }
  if(!matches.length&&!explicit)return null;
  if(!matches.length)return '图库中没有符合条件的记录。图里没显示的配置我不会猜。';
  const duration=r=>r.time?Number(r.time.split(':')[0])*60+Number(r.time.split(':')[1]):Infinity;
  const practical=/打法|怎么打|怎么玩|怎么配|怎么过|实战|配置/.test(text);
  const wantBoon=/祝福|配装|怎么配|拿什么|带什么/.test(text);
  if(wantBoon&&!matches.some(r=>r.boons||r.iconBoons))return explicit?'有匹配的截图，但图中没有辨清祝福。':null;
  const details=r=>(r.boons||r.iconBoons?4:0)+(r.pact?2:0)+(r.mirror?1:0);
  matches.sort((a,b)=>speed?duration(a)-duration(b):
    (maximum?(b.level??-1)-(a.level??-1):0)||
    (wantArcana?Number(!!b.activeCards)-Number(!!a.activeCards):0)||
    ((wantBoon||practical)?details(b)-details(a):0)||
    (b.level??-1)-(a.level??-1)||duration(a)-duration(b));
  const counts=[1,2].map(g=>matches.filter(r=>r.game===g).length);
  const header=(/名人堂/.test(text)?'热度名人堂':'群内通关截图')+' · 匹配 '+matches.length+' 局'+(!game&&!/名人堂/.test(text)?'（一代 '+counts[0]+'，二代 '+counts[1]+'）':'')+(seed?' · '+seed:'')+'，仅列图中可见内容';
  const picks=!game&&counts.every(Boolean)?[1,2].map(g=>matches.find(r=>r.game===g)):matches.slice(0,wantMirror||wantPact||wantArcana?1:2);
  if(/其他形态/.test(text)&&picks.length===2&&picks[0].weapon===picks[1].weapon){
    const alternative=matches.find(m=>m.weapon&&m.weapon!==picks[0].weapon);
    if(alternative)picks[1]=alternative;
  }
  if(/统计|分布|各武器|多少局|几局/.test(text)){
    const counts=new Map();
    for(const r of matches){
      const val=weapon?(r.level==null?'未辨清':r.level+(r.game===1?'热':'恐惧')):(r.weapon||r.aspect||'武器未辨清');
      counts.set(val,(counts.get(val)||0)+1);
    }
    return header+'\n'+[...counts].sort((a,b)=>b[1]-a[1]).slice(0,25).map(([label,n])=>label+' '+n+'局').join('、');
  }
  return [header,...picks.map((r,n)=>{
    const title=[r.hall?'名人堂':r.auto?'自动识别，未复核':'','哈'+r.game,r.weapon,r.aspect,r.level===null?'难度未辨清':r.level+(r.game===1?'热':'恐惧'),r.time,r.seed].filter(Boolean).join(' · ');
    const pact=wantPact||practical&&n===0&&r.pact,mirror=wantMirror||practical&&n===0&&r.mirror;
    const arcana=r.game===2&&(r.arcana||r.activeCards)&&(wantArcana||practical||n===0);
    const inferred=r.iconFields?.filter(k=>({pact,mirror,arcana,activeCards:arcana,boons:r.iconBoons,weapon:r.weapon})[k])
      .map(k=>({pact:r.game===2?'誓约':'契约',mirror:'镜子',boons:'补充图标',arcana:'悟性',activeCards:'卡牌',weapon:'武器形态'})[k]);
    return [title,r.boons?'祝福/强化：'+r.boons:'',r.iconBoons?'补充图标：'+r.iconBoons:'',
      pact?'难度配置（可辨部分）：'+r.pact:'',mirror?'镜子（可辨部分）：'+r.mirror:'',
      arcana?cardLine(r):'',
      inferred?.length?inferred.join('、')+'来自图标自动识别，未逐项复核。':''].filter(Boolean).join('\n');
  })].join('\n');
}
