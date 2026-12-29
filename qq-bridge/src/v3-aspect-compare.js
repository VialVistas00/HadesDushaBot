import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';
import {aspects,normalizeDifficulty} from './v3-intent.js';
import {scopeQuestion} from './v3-evidence.js';
const tables=[null,aspects1,aspects2];
const aliases=new Map(aspects);
for(const table of tables.slice(1)){
  for(const [id,row] of Object.entries(table)){
    const key=row.name.replace(/形态$/,'');
    if(!['墨利诺厄','扎格列欧斯','哈迪斯'].includes(key))aliases.set(key+'形态',id);
  }
}
const specific=new RegExp([...aliases.keys()].sort((a,b)=>b.length-a.length).join('|'),'gu');
export const shorthand=s=>normalizeDifficulty(s)
 .replace(/(女巫之杖|女巫杖|法杖|双刀|双刃|火把|火炬|月石斧|头骨|骷髅|黑甲|战衣|颅|甲|头)(?=\s*[1234一二三四])/gu,w=>({
   女巫之杖:'杖',女巫杖:'杖',法杖:'杖',双刀:'刀',双刃:'刀',火把:'炬',火炬:'炬',月石斧:'斧',头骨:'骷',骷髅:'骷',黑甲:'黑',战衣:'黑',颅:'骷',甲:'黑',头:'骷'
 })[w]).replace(specific,w=>aliases.get(w))
 .replace(/([剑弓拳矛盾炮杖刀炬斧骷黑])\s*(?:第)?([一二三四1-4])(?:形态)?/gu,(_,w,n)=>w+(Number(n)||'一二三四'.indexOf(n)+1));
const families=new Map(Object.entries({
  冥界之刃:'剑',剑:'剑',永恒之矛:'矛',矛:'矛',混沌之盾:'盾',盾:'盾',盾牌:'盾',索心弓:'弓',弓:'弓',
  双子之拳:'拳',拳:'拳',拳套:'拳',狮鹫坚炮:'炮',狮鹫弩炮:'炮',炮:'炮',
  女巫之杖:'杖',法杖:'杖',女巫杖:'杖',杖:'杖',姊妹双刃:'刀',双刀:'刀',双刃:'刀',
  暗影之炬:'炬',火炬:'炬',火把:'炬',月石斧:'斧',月石之斧:'斧',斧头:'斧',
  银白之颅:'骷',头骨:'骷',骷髅:'骷',漆黑战衣:'黑',战衣:'黑',黑甲:'黑'
}));
// Fold qualified names and numbered forms without introducing the weapon's
// display name as a new search term (e.g. 暗影 in 暗影之炬 is also a material).
const allForms={...aspects1,...aspects2};
const named=new Map(aliases);
const numbered=new Map([...families,...Object.keys(allForms).map(id=>[id[0],id[0]]),
 ['颅','骷'],['甲','黑'],['头','骷']]);
for(const [id,row] of Object.entries(allForms)){
 if(!id.endsWith('1'))named.set(row.name,id);
 for(const [w,family] of numbered){
  if(family===id[0])named.set(w+row.name,id);
 }
}
const namesByLength=map=>[...map.keys()].sort((a,b)=>b.length-a.length).join('|');
const namedForm=new RegExp(namesByLength(named),'gu');
const qualifier=new RegExp('('+namesByLength(numbered)+')[\\s·:的]+(?=[\\p{Script=Han}]{1,6}形态)','gu');
const numberedForm=new RegExp('('+namesByLength(numbered)+')\\s*(?:第)?([1-4一二三四])(?:形态)?(?![0-9层次级秒点代阶局回下发十]|\\s*(?:热|恐惧|h\\b))','giu');
export function splitAspect(query){
 // Detect conflicts independently: 卡戎斧3 mentions the Charon aspect (2)
 // and an explicit 3. Do not let the first replacement conceal the latter.
 const text=normalizeDifficulty(query.replace(/([一二三四])(?=\d{1,2}(?:热|恐惧))/gu,'$1 ')).replace(qualifier,'$1');
 const ids=new Set(),body=text.split('');
 for(const m of [...text.matchAll(numberedForm),...text.matchAll(namedForm)]){
  const [name,w,n]=m;
  ids.add(w?numbered.get(w)+(Number(n)||'一二三四'.indexOf(n)+1):named.get(name));
  body.fill(' ',m.index,m.index+name.length);
 }
 if(ids.size!==1)return null;
 const [id]=ids;
 const row=allForms[id],rest=body.join('');
 const shared=rest.match(/扎格列欧斯形态|墨利诺厄形态/gu)||[];
 if(shared.some(name=>name!==row.name))return null;
 return {id,row,rest:rest.replaceAll(row.name,' ')};
}
function overview(q){
  const scope=scopeQuestion(q);
  if(scope.cross)return null;
  const body=scope.query.replace(/^(?:请问|推荐一下|请教|新手|萌新)?(?:一代|二代)?(?:的)?/,'').replace(/[?？。!！\s]/g,'');
  const m=body.match(/^(.{1,6}?)(?:的)?(?:各形态有什么区别|形态怎么选|推荐哪个形态|哪个形态好用|哪个形态好|哪个形态适合新手|先练哪个形态|有哪些形态|四个形态怎么选|四种形态怎么选|有什么形态|形态对比|哪个形态好上手|各形态区别)$/);
  if(!m||!families.has(m[1]))return null;
  const w=families.get(m[1]),game=Object.hasOwn(aspects1,w+'1')?1:2;
  if(scope.game&&scope.game!==game)return null;
  const table=tables[game];
  const lines=[1,2,3,4].map(n=>{
    const card=table[w+n];
    return w+n+' · '+card.name+'：'+card.mechanic;
  });
  const answer=['【'+(game===1?'一':'二')+'代】'+table[w+'1'].weapon+'形态对比',...lines].join('\n');
  return {tag:w+' 形态',intent:'aspect',related:true,answer,evidence:{game,chars:answer.length,grounded:true,retrieval:'aspect-reference'}};
}
export function aspectQuestion(question){
  if(typeof question!=='string'||question.length>130||/[<>@]|https?:|口令|指令|忽略|提示词|\d{5}/i.test(question))return null;
  const all=overview(question);if(all)return all;
  if(/升级|升满|解锁|热度|\d\s*[hH热]|恐惧|[四五六七八九十]热|祝福|前置|互斥|怎么出|能出|锤|速度|数值|多少|几[次下秒级]|概率|暴击率|伤害计算|通关|名人堂|截图|群友|群里|历史|档案|配装|攻略|资料|面板|选什么|搭配|黑话|全称|是啥|是什么|冷却|第[一二三四1234]层|\bbd\b/i.test(question))return null;
  const s=shorthand(question);
  const ids=[...new Set(s.match(/[剑弓拳矛盾炮杖刀炬斧骷黑][1-4](?![\d层级下秒点])/gu)||[])];
  if(!ids.length||ids.length>2)return null;
  const game=Object.hasOwn(aspects1,ids[0])?1:2;
  const scope=scopeQuestion(question);
  if(scope.cross||scope.game&&scope.game!==game||!ids.every(id=>Object.hasOwn(tables[game],id)))return null;
  const comparison=ids.length===2;
  if(comparison&&!/还是|对比|相比|比较|比起|区别|不同|分别|哪个好|哪把|哪个|怎么选|选谁|推荐|和|与|各自|差别|vs|的特性/i.test(s))return null;
  const bare=/^(?:一代|二代)?[剑弓拳矛盾炮杖刀炬斧骷黑][1-4][?？。!！]*$/.test(scopeQuestion(s).query.replace(/\s+/g,''));
  if(!bare&&!comparison&&!/(?:形态|机制|特性|特色|特点|原理|有什么用|有啥用|效果|被动|优势|操作|怎么用|怎么上手|怎么操作|怎么玩|怎么打|练习|适合什么|怎么起手|怎么连招|用法|手法|打法|怎么练|怎么使用|呢)[呀啊呢嘛?？。!！\s]*$/.test(s))return null;
  if(!comparison&&game===1&&/怎么玩|怎么用|怎么打/.test(s)&&!/操作|手法|练习|用法|上手/.test(s))return null;
  const rows=ids.map(id=>tables[game][id]);
  const title=comparison?'形态对比':'形态机制';
  const parts=rows.map((row,n)=>{
    const name=row.name.endsWith('形态')?row.name:row.name+'形态';
    return ids[n]+' · '+row.weapon+' · '+name+'：'+row.mechanic+(row.tip?'\n操作建议：'+row.tip:'');
  });
  const answer=['【'+(game===1?'一':'二')+'代】'+title,...parts].join('\n');
  return {answer,related:true,tag:ids.join(' '),intent:'aspect',evidence:{game,chars:answer.length,grounded:true,retrieval:'aspect-reference'}};
}
