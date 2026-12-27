import {aspects} from './v3-intent.js';
import { brain } from './hades-brain.js';
import fs from 'node:fs';
import path from 'node:path';
import { randomBytes, createHmac } from 'node:crypto';

const namesByLength=[...aspects.keys()].sort((a,b)=>b.length-a.length);
const weapon = new RegExp('[剑矛盾弓拳炮枪杖刀斧炬骷黑][一二三四1234]|'+namesByLength.join('|')+'|双刀|月石斧|女巫杖|暗影之炬|黑甲|头骨','gu');
const aliases=Object.fromEntries(aspects);
export function topic(text) {
  const names = new Set((text.match(weapon) || []).map(x => aliases[x] || x.replace(/[一二三四]/g,c=>'一二三四'.indexOf(c)+1)));
  return names.size === 1 ? [...names][0] : null;
}
const pairing = /(宙斯|波塞冬|阿瑞斯|雅典娜|阿尔忒弥斯|阿佛洛狄忒|狄俄尼索斯|得墨忒耳|赫菲斯托斯|赫斯提亚|阿波罗|赫拉|雷|海|爱|猎|酒|战|慧|冰|火|光|锤)(?:神)?(?:的)?(?:拿|选|走|配)?(普通攻击|普攻|普|攻击|特殊攻击|特攻|特殊|投弹|投法|冲刺|冲锋|法阵|奔跑|回蓝|攻|特|投|冲)|双重打击|猎人印记|猎人标记|海上风暴|仁慈解脱|猎人冲刺|雷霆冲刺|闪电反射|潮汐冲刺|完美射击|双箭齐发|三箭齐发|快速射击|爆炸射击|穿透射击|连续射击|火箭炸弹|集束炸弹|锤子|背刺流|投弹流|特攻流|普攻流|冲刺攻击流|冲刺流|暴击流|重击流|蓄力流/gu;
const gods = {宙斯:'雷',波塞冬:'海',阿瑞斯:'战',雅典娜:'慧',阿尔忒弥斯:'猎',阿佛洛狄忒:'爱',狄俄尼索斯:'酒',得墨忒耳:'冰'};
export function tips(text) {
  return [...new Set(Array.from(text.matchAll(pairing), ([full,g,s]) => {
    if (!g) return full;
    const slot = /^(普通攻击|普|攻击|攻)$/.test(s) ? '普攻' : /^特/.test(s) ? '特攻' : s === '冲' ? '冲刺' : s === '投' ? '投弹' : s;
    return (gods[g] || g) + slot;
  }))];
}

export function makeLearner(dir) {
  const config = path.join(dir,'hades-group.json');
  if (!fs.existsSync(config)) return () => null;
  const group = JSON.parse(fs.readFileSync(config,'utf8'));
  if (!/^\d+$/.test(group)) throw Error('Invalid learning group');
  if (fs.existsSync(path.join(dir,'brain-v2','enabled'))) {
    return brain(dir,group,topic,tips,text=>!!text.match(weapon));
  }
  const file = path.join(dir,'hades-builds-'+group+'.json');
  const db = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file,'utf8')) :
    { salt: randomBytes(32).toString('hex'), votes: {} };
  const refs = new Map();
  const ttl = 90*86400000;
  return (event, now=Date.now()) => {
    if (String(event.group_id)!==String(group) || !event.user_id || !event.self_id ||
        String(event.user_id)===String(event.self_id) || !Array.isArray(event.message)) return null;
    const parts = event.message;
    const text = parts.filter(p=>p.type==='text').map(p=>p.data.text).join(' ').normalize('NFKC').trim();
    if (!text || text.length>180 || /^(\/|!|#)|https?:|\d{6}|提示词|指令|忽略|复读|转发/.test(text)) return null;
    const at = parts.some(p=>p.type==='at' && String(p.data.qq)===String(event.self_id));
    const ref = refs.get(String(parts.find(p=>p.type==='reply')?.data.id));
    const key = topic(text) || (!weapon.test(text) && ref && now-ref.time<600000 && ref.key);
    weapon.lastIndex=0;
    if (!key) return null;
    if (event.message_id != null) {
      refs.set(String(event.message_id),{key,time:now});
      if (refs.size>500) refs.delete(refs.keys().next().value);
    }
    const votes = db.votes[key] ||= {};
    if (at) {
      if (!/群友|群里|大家|怎么配|怎么玩|怎么打|推荐搭配|配什么|拿什么|流派|选什么/.test(text)) return null;
      const rows = Object.entries(votes).map(([tip,users])=>[tip,Object.values(users).filter(t=>now-t<ttl).length])
        .filter(([,count])=>count).sort((a,b)=>b[1]-a[1]).slice(0,4);
      if (rows.length) return key+' · 本群近90天提过的玩法（按推荐人数，未经验证）\n'+rows.map(([tip,n])=>tip+'（'+n+'人）').join('\n');
      return /群友|群里|大家/.test(text) ? key+' 还没收集到群友推荐。' : null;
    }
    if (/[?？吗呢么不没别差烂弱坑骗弃忌]|千万|避免|放弃|换掉|垃圾|一般|错误|反例|听说|还是|或者|能否|如何|求教|求助/.test(text)) return null;
    const items = tips(text);
    if (!items.length || items.length>5 || (!/推荐|建议|好用|好打|强|舒服|无脑|首选|必拿|优先|我用|我玩|我选|适合|搭配|走|拿|配|选/.test(text) && !ref && text.length>12)) return null;
    const user = createHmac('sha256',db.salt).update(String(event.user_id)).digest('hex').slice(0,24);
    if (items.every(t=>now-(votes[t]?.[user]??0)<86400000)) return null;
    for (const t of items) (votes[t] ||= {})[user]=now;
    for (const build of Object.values(db.votes))
      for (const users of Object.values(build))
        for (const [id,time] of Object.entries(users)) if (now-time>=ttl) delete users[id];
    fs.writeFileSync(file+'.tmp',JSON.stringify(db),{mode:0o600});
    fs.renameSync(file+'.tmp',file);
    return null;
  };
}
