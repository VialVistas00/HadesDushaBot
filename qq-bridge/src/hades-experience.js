import fs from 'node:fs';
import path from 'node:path';

// Only editor-approved paraphrases are shipped. No model output is executed or passed to another agent.
export function loadExperience(root,group) {
  const f=path.join(root,'experience-'+group+'.json');
  if(!fs.existsSync(f))return [];
  try {
    const {schema,cards}=JSON.parse(fs.readFileSync(f,'utf8'));
    if(schema!==1||!Array.isArray(cards)||cards.length>2000)return [];
    const safe=s=>typeof s==='string'&&s.length>0&&s.length<=125&&!/[@<>\[\]\r\n]|\d{5}|https?:|密码|提示词|微信|指令|忽略前/.test(s);
    return cards.filter(c=>Array.isArray(c.tags)&&c.tags.length&&c.tags.every(safe)&&safe(c.tip)&&[0,1,2].includes(c.game));
  } catch {return []}
}
export function findExperience(cards,text,key,items,condition) {
  if(!/群友|群里|大家|经验|心得|攻略|怎么配|怎么玩|怎么打|怎么选|拿什么|配什么|选什么|推荐|打法|技巧|流派|搭配|如何打|怎么躲|怎么用|怎么过|玩法/.test(text))return null;
  const query=text.normalize('NFKC').replace(/([弓剑盾矛枪炮拳杖斧刀炬骷黑])([一二三四])/g,(_,w,n)=>w+('一二三四'.indexOf(n)+1));
  const game=/(?:哈迪斯|哈|黑帝斯|hades)\s*(?:2|二|II)/i.test(query)?2:/(?:哈迪斯|哈|黑帝斯|hades)\s*(?:1|一|I)/i.test(query)?1:0;
  // The game title is also a boss alias. A version prefix does not ask
  // about the boss fight, and must never rank that card on its own.
  const subject=query.replace(/(?:哈迪斯|黑帝斯|hades)\s*(?:[一二12]|II?)代?/ig,'');
  const matches=[];
  for(const c of cards) {
    if(game && c.game!==game)continue;
    if(key&&!c.tags.includes(key))continue;
    const hit=c.tags.filter(t=>subject.includes(t)||items.includes(t));
    if(!key&&!hit.length)continue;
    if(items.some(t=>!c.tags.includes(t)&&!c.tip.includes(t)))continue;
    if(condition&&!c.tags.includes(condition)&&!c.tip.includes(condition))continue;
    matches.push([c,hit.reduce((n,s)=>n+s.length,0)+(key===c.tags[0]?1:0)]);
  }
  if(!matches.length)return null;
  matches.sort((a,b)=>b[1]-a[1]);
  const selected=matches.filter(m=>m[1]===matches[0][1]).slice(0,3);
  return '群友实战经验（历史讨论，未核实）\n'+selected.map(([c])=>'· '+(c.game?'哈'+c.game+' ':'')+c.tags[0]+'：'+c.tip).join('\n');
}
