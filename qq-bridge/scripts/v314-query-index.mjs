// Export reviewed aliases with the same spelling the QQ router uses.
// No learner state, user inputs, URLs or chat records are read here.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {aspects1} from '../src/v3-aspects1.js';
import {aspects2} from '../src/v3-aspects2.js';
import {aspects} from '../src/v3-intent.js';
import {glossaryAnswer} from '../src/v3-glossary.js';

export function buildQueryIndex(){
 const weapons={},slots={};
 for(const [i,table] of [aspects1,aspects2].entries()){
  const game=i+1;
  for(const [id,row] of Object.entries(table)){
   const aliases=new Set([...aspects].filter(([,v])=>v===id).map(([k])=>k));
   if(!id.endsWith('1'))aliases.add(row.name);
   const family={杖:['法杖','女巫杖'],刀:['双刀','双刃'],斧:['月石斧'],炬:['火把','火炬'],骷:['头骨','骷髅','颅'],黑:['战衣','黑甲','甲']}[id[0]]||[];
   for(const w of [id[0],row.weapon,...family]){
    aliases.add(w+id[1]);aliases.add(w+'一二三四'[+id[1]-1]);
   }
   weapons[id]={game,weapon:row.weapon,name:row.name,aliases:[...aliases].sort(),mechanic:row.mechanic,tip:row.tip,refs:row.refs};
  }
  for(const god of '雷海爱战慧猎酒冰后火光匠')for(const slot of game===1?'普特投冲大':'普特阵跑蓝'){
   const short=god+slot;
   const hit=glossaryAnswer((game===1?'一代':'二代')+short+'是什么意思');
   if(hit?.evidence?.game!==game)continue;
   const m=hit.answer.match(/指(.+?)的(.+?)祝福「(.+?)」/);
   if(!m)continue;
   const [,deity,action,name]=m;
   const names={雷:'雷神',海:'海神',爱:'爱神',战:'战神',慧:'慧神',猎:'猎神',酒:'酒神',冰:'冰神',后:'天后',火:'火神',光:'光神',匠:'匠神'};
   const aliases=new Set([short,name,deity+action,deity+'的'+action,names[god]+action,names[god]+'的'+action]);
   const long={普:'普攻',特:'特攻',冲:'冲刺',投:'投弹',蓝:'回蓝',阵:'法阵',跑:'奔跑',大:'援助'}[slot];
   aliases.add(god+long);
   for(const n of [deity,names[god]]){aliases.add(n+long);aliases.add(n+'的'+long)}
   (slots[short]??=[]).push({game,name,aliases:[...aliases].sort()});
  }
 }
 return {weapons,slots};
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
 const index=buildQueryIndex(),p=new URL('../../hades-kb/v5/dusa_lexicon.json',import.meta.url);
 const s=JSON.stringify(index,null,1)+'\n';
 if(process.argv.includes('--check')){
  if(fs.readFileSync(p,'utf8')!==s)throw Error('stale query index');
 }else fs.writeFileSync(p,s);
 console.log('weapon forms',Object.keys(index.weapons).length,'boon slots',Object.values(index.slots).flat().length);
}
