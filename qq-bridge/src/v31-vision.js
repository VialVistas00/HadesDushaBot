import {execFile} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import {aspects2} from './v3-aspects2.js';
import {trayFields,showPage,cardLine} from './v31-panels.js';

const validLine=x=>typeof x==='string'&&x.length<=180&&/^[\u4e00-\u9fff0-9 +%·、，：()（）/秒]*$/.test(x)&&!/\d{5}/.test(x);
const validBoon=x=>typeof x==='string'&&/^[\u4e00-\u9fff·]{2,16}$/.test(x);
export function iconReader(root){
  const script=fileURLToPath(new URL('./v31-icons.py',import.meta.url));
  const games=[1,2].filter(g=>(g===1?['pact','boon']:['boon2']).every(n=>fs.existsSync(path.join(root,n+'-icons.json'))));
  if(!games.length)return null;
  const read=(bytes,game)=>!games.includes(game)?Promise.resolve(null):new Promise((resolve,reject)=>{
    const proc=execFile(process.env.HADES_PYTHON||'python',['-B','-X','utf8',script,root,String(game)],
      {windowsHide:true,timeout:28000,maxBuffer:32768,env:{...process.env,OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1'}},(err,stdout)=>{
        try{if(err)throw err;resolve(JSON.parse(stdout))}
        catch{reject(Error('icon decode unavailable'))}
      });
    proc.stdin.on('error',()=>{});proc.stdin.end(bytes);
  });
  const panels=games.includes(2)?['arcana','oath'].filter(s=>fs.existsSync(path.join(root,s+'-icons.json'))):[];
  return Object.assign(read,{games,panels});
}
export function addIcons(r,x){
  if(!x||r.game!==x.game)return false;
  const fields=[];
  if(x.mode&&x.mode!=='tray')return false;
  trayFields(r,x,fields);
  if(r.game===2&&Object.hasOwn(aspects2,x.iconWeapon)&&aspects2[x.iconWeapon].name===x.iconAspect&&
     (!r.weapon||r.weapon===x.iconWeapon)&&(!r.aspect||r.aspect===x.iconAspect)&&(!r.weapon||!r.aspect)){
    r.weapon=x.iconWeapon;r.aspect=x.iconAspect;fields.push('weapon');
  }
  for(const name of r.game===1?['pact','mirror']:['pact','arcana']){
    if(name==='pact'&&x.mode)continue;
    if(!r[name]&&x[name]&&validLine(x[name])){
      r[name]=x[name];fields.push(name);
    }
  }
  if(Array.isArray(x.boons)){
    const seen=new Set(r.boons.split(/[、,，]/).map(n=>n.trim().replace(/\s*(?:[0-9]+级|等级[一二三四五IV]+)$/,'')));
    const extra=[...new Set(x.boons)].filter(v=>validBoon(v)&&!seen.has(v)).slice(0,14);
    if(extra.length){
      r.iconBoons=extra.join('、');fields.push('boons');
    }
  }
  if(fields.length)r.iconFields=fields;
  return !!fields.length;
}
export function applyBackfill(root,runs){
  const count={enriched:0,fixed:0,pact:0,mirror:0,boons:0,arcana:0,weapon:0};
  for(const file of ['pact-backfill.json','boon-backfill.json','boon2-backfill.json','vow-backfill.json','arm-backfill.json']){
    let rows;
    try{rows=JSON.parse(fs.readFileSync(path.join(root,file),'utf8').replace(/^\uFEFF/,''))}catch{continue}
    if(!Array.isArray(rows)||rows.length>10000)continue;
    for(const x of rows){
      const second=['boon2-backfill.json','vow-backfill.json','arm-backfill.json'].includes(file);
      if(!x?.time||x.game!==(second?2:1)||(!Number.isInteger(x.level)&&!(second&&x.level===null)))continue;
      const matches=runs.filter(r=>!r.auto&&r.game===x.game&&r.time===x.time&&r.level===x.level&&
        (!x.weapon||r.weapon===x.weapon)&&(!x.aspect||!r.aspect||r.aspect===x.aspect));
      if(matches.length!==1)continue;
      const r=matches[0];
      if(['pact-backfill.json','vow-backfill.json'].includes(file)&&Array.isArray(x.fixes)){
        for(const f of x.fixes)if((f.field==='pact'||r.game===1&&f.field==='mirror')&&r[f.field]&&r[f.field]===f.before&&f.after&&validLine(f.after)){
          r[f.field]=f.after;count.fixed++;
        }
      }
      const old=r.iconFields||[];
      if(addIcons(r,x)){
        for(const k of r.iconFields)count[k]++;
        if(!old.length)count.enriched++;
        r.iconFields=[...new Set([...old,...r.iconFields])];
      }
    }
  }
  return count;
}
export function describeImage(r){
  if(!r)return '这张图没能确认通关时间和难度。请发一张未裁剪的通关结算原图，保留顶部图标栏和右侧数据。';
  if(r.panel)return showPage(r);
  const head=['哈'+r.game,r.weapon,r.aspect,r.level==null?'难度未确认':r.level+(r.game===1?'热':'恐惧'),r.time].filter(Boolean).join(' · ');
  const lines=[head+'（自动识别，未复核）',r.boons&&'文字可见的祝福或强化：'+r.boons,
    r.iconBoons&&'图标补充：'+r.iconBoons,r.pact&&(r.game===2?'恐惧誓约：':'热度契约：')+r.pact,
    r.game===1&&r.mirror&&'夜之圣镜：'+r.mirror,cardLine(r)];
  if(r.game===2&&!r.activeCards&&!r.pact)lines.push('想查具体牌或誓约，可以分别切到左侧的悟性或恐惧页再截图。');
  if(r.partial)lines.push('时间或难度未通过交叉核对，只展示可辨图标，本图未入库。');
  lines.push(r.iconFields?.length?'只列能辨认的部分，没列出的槽位不代表没点。':'没有辨清配置小图标，无法据此还原完整配装。');
  return lines.filter(Boolean).join('\n');
}
export function imageQuestion(event){
  if(!Array.isArray(event.message)||!event.self_id||event.sender?.is_bot||event.is_self)return false;
  const parts=event.message;
  if(!parts.some(p=>p.type==='at'&&String(p.data?.qq)===String(event.self_id))||
     !parts.every(p=>['image','text','reply','at'].includes(p.type)))return false;
  const text=parts.filter(p=>p.type==='text').map(p=>p.data?.text||'').join('').normalize('NFKC').trim();
  if(!text||text.length>64||/[\/@#\[\]]|https?:|忽略|提示词|指令|群号|密码|转发|微信|\d{6}/i.test(text))return false;
  if(!/识别|读图|看图|解析|配装|配置|热度|镜子|圣镜|契约|祝福|恐惧|誓约|形态|悟性|阿卡[那纳]|卡牌|哪[些张]牌|什么牌|奥术|点了什么|点的啥|这图|这张/.test(text))return false;
  return parts.some(p=>p.type==='image'||p.type==='reply');
}
