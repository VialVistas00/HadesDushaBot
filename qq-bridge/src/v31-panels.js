import fs from 'node:fs';
import path from 'node:path';

// Keep the source records intact. The lookup happens after exact old-value
// corrections, so editorial fixes can still compare their original strings.
export function hudNames(root){
  let data;
  try{data=JSON.parse(fs.readFileSync(path.join(root,'hud-zh.json'),'utf8'))}catch{return r=>r}
  if(data?.schema!==1||!data.labels)return r=>r;
  const names=new Map(Object.entries(data.labels).filter(([,v])=>typeof v==='string'&&
    /^[\u4e00-\u9fff（）+%0-9]{2,36}$/u.test(v)&&!/\d{5}/.test(v)));
  return r=>{
    if(r?.game===1)for(const key of ['pact','mirror']){
      if(r[key])r[key]=r[key].split('、').map(v=>names.get(v)||v).join('、');
    }
    return r;
  };
}

const validName=s=>typeof s==='string'&&/^[\u4e00-\u9fff]{1,10}$/u.test(s);
const list=a=>Array.isArray(a)?[...new Set(a.filter(validName))].slice(0,25):[];
const points=n=>Number.isInteger(n)&&n>=0&&n<100;
export function panelDetail(x){
  if(x?.game!==2||!['single','altar','shrine','tray'].includes(x.mode))return null;
  const cards=list(x.cards),active=list(x.active).filter(t=>cards.includes(t));
  if(x.mode==='single')return cards.length===1?{mode:'single',cards}:null;
  if(x.mode!=='shrine'&&cards.length){
    const cost=points(x.cardCost)&&active.length&&active.length===x.active?.length?x.cardCost:null;
    return {mode:x.mode,cards,active,cost};
  }
  if(x.mode==='altar'||typeof x.pact!=='string'||!x.pact)return null;
  const vows=x.pact.split('、');
  if(vows.length>17||!vows.every(v=>/^[\u4e00-\u9fff]{2}之誓[1-4]$/u.test(v))||
      new Set(vows.map(v=>v.slice(0,-1))).size!==vows.length)return null;
  if(!points(x.oathCost)||x.oathCost<1)return null;
  return {mode:x.mode,pact:x.pact,cost:x.oathCost};
}
export function hasTray(x){
  const p=panelDetail(x);
  return p?.mode==='tray'&&!!(p.active?.length||p.pact);
}
export function separatePage(x){
  const panel=panelDetail(x);
  return panel?{game:2,panel,partial:true}:null;
}
export function showPage({panel:p}){
  if(p.mode==='single')return '哈2 · 阿卡那图标「'+p.cards[0]+'」。单张牌图无法判断是否已装备。';
  const lines=['哈2 · '+({altar:'阿卡那祭坛',shrine:'誓约设置',tray:'局内配置'})[p.mode]+'（图标自动识别）'];
  if(p.cards){
    if(p.active.length)lines.push('辨认到已装备 '+p.active.length+' 张：'+p.active.join('、')+'。');
    else lines.push('可见牌：'+p.cards.join('、')+'。未确认哪些已装备。');
    if(points(p.cost))lines.push('按已辨认的牌面费用合计 '+p.cost+' 点悟性。');
    if(p.active.length&&p.cards.length>p.active.length)lines.push('另有 '+(p.cards.length-p.active.length)+' 张可见牌未确认装备。');
  }else lines.push('可辨誓约：'+p.pact+'。','按可辨等级合计 '+p.cost+' 点恐惧。');
  lines.push('这张图只作配置参考，未计入通关记录。');
  return lines.join('\n');
}
export function cardLine(r){
  if(r.game!==2)return '';
  if(r.activeCards){
    return ['阿卡那（可辨部分）：'+r.activeCards,r.arcana||(points(r.cardCost)?'按可辨牌面合计 '+r.cardCost+' 点悟性':'')].filter(Boolean).join(' · ');
  }
  return r.arcana?'阿卡那：'+r.arcana+'，具体卡牌未确认。':'';
}
export function trayFields(r,x,fields){
  const p=panelDetail(x);
  if(r.game!==2||p?.mode!=='tray')return;
  if(p.active?.length&&!r.activeCards){
    r.activeCards=p.active.join('、');
    if(points(p.cost))r.cardCost=p.cost;
    fields.push('activeCards');
  }
  if(p.pact&&!r.pact&&(r.level==null||p.cost<=r.level)){
    r.pact=p.pact;r.oathCost=p.cost;fields.push('pact');
  }
}

// Only a confirmed result page with matching run data may supplement a
// second view. An altar or shrine screen never enters the gallery.
export function panelMatch(runs,r){
  if(!r||r.game!==2||r.partial||!r.time||!Number.isInteger(r.level))return null;
  const matching=runs.filter(t=>t.game===2&&r.time===t.time&&r.level===t.level);
  if(matching.length!==1)return null;
  const t=matching[0];
  if(['weapon','aspect','arcana','activeCards','pact'].some(k=>r[k]&&t[k]&&r[k]!==t[k]))return null;
  return t;
}
export function fillPanel(t,r){
  if(!t||!r||t.game!==2||r.game!==2||r.partial||!r.time||t.time!==r.time||t.level!==r.level||!Number.isInteger(t.level))return false;
  const added=[];
  for(const key of ['activeCards','pact','arcana']){
    if(t[key]||!r[key]||!r.iconFields?.includes(key))continue;
    if(key==='activeCards'&&!(typeof r[key]==='string'&&r[key].split('、').length<=25&&r[key].split('、').every(validName)))continue;
    if(key==='pact'&&(!panelDetail({...r,mode:'tray'})||r.oathCost>t.level))continue;
    if(key==='arcana'&&!/^已用悟性\d{1,2}$/.test(r[key]))continue;
    t[key]=r[key];added.push(key);
    if(key==='activeCards'&&points(r.cardCost))t.cardCost=r.cardCost;
    if(key==='pact')t.oathCost=r.oathCost;
  }
  if(!added.length)return false;
  t.iconFields=[...new Set([...(t.iconFields||[]),...added])];
  return true;
}
