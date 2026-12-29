import fs from 'node:fs';
import path from 'node:path';
import {archived,archivedGateName,revisedGuide} from './v31-editions.js';
const simplify=s=>s.normalize('NFKC').toLowerCase()
  .replace(/([弓剑矛盾拳炮杖斧刀炬甲头])\s*([一二三四])/g,(_,w,n)=>w+('一二三四'.indexOf(n)+1))
  .replace(/夜之圣镜|镜子/g,'圣镜').replace(/锤子|锤改/g,'锤').replace(/打法|配装|流派|套路|玩法|构筑/g,'bd')
  .replace(/好感度|锁心|送礼/g,'好感').replace(/刷取|怎么刷/g,'速刷').replace(/解锁条件/g,'解锁')
  .replace(/同伴|玩偶/g,'伴偶').replace(/死神/g,'塔纳托斯').replace(/黑夜女神|倪克斯/g,'尼克斯')
  .replace(/喀戎/g,'弓2').replace(/赫拉弓/g,'弓3').replace(/关刀|关羽/g,'矛4').replace(/罗摩/g,'弓4').replace(/贝奥武夫/g,'盾4')
  .replace(/战衣/g,'黑甲').replace(/火把/g,'火炬').replace(/女巫杖/g,'法杖').replace(/利刃双刀|双刃/g,'双刀')
  .replace(/(怎么|如何|应该|推荐|有什么|求助|想问|哪些|请问|攻略|指南|资料|群文件|查一下|查查|新版本|早期|旧版|最新版|以前|过时|石头|请|帮我|给我|比较|具体|分析|介绍|讲讲|里面|有没有|什么|相关|实战|看看|哈迪斯|hades)/g,' ')
  .replace(/(?:哈|第)\s*[12一二]代?|[一二]代/g,' ').replace(/[^a-z0-9\u4e00-\u9fa5]/g,' ').trim();
function grams(s){
  const tokens=new Set(s.match(/[剑盾矛弓拳炮刀杖斧炬甲头][1-4]|锤|bd/g)||[]);
  for(const t of s.split(/\s+/))for(let i=1;i<t.length;i++)tokens.add(t.slice(i-1,i+1));
  return [...tokens];
}
export function loadGuides(root,group) {
  const file=path.join(root,'guides-'+group+'.json');
  if(!fs.existsSync(file))return ()=>null;
  let data;
  try {data=JSON.parse(fs.readFileSync(file,'utf8'))}catch{return ()=>null}
  if(!Array.isArray(data))return ()=>null;
  const docs=data.filter(x=>[1,2].includes(x.game)&&[x.title,x.text,x.section].every(s=>typeof s==='string')&&
    !/https?:|@|\[CQ:|\d{7}|[\u202A-\u202E]/i.test(x.text+x.section+x.title))
    .map(revisedGuide).map(d=>({...d,h:simplify(d.title),sec:simplify(d.section),body:simplify(d.text)}));
  return (text,weapon,items=[])=>{
    const beginner=/新手|开荒|萌新|入门|刚玩|萌新|刚买|首通/.test(text);
    if(beginner&&/武器|哪把|哪一把|先练|哪种兵器/.test(text)&&!weapon&&!/解锁|升级|隐藏|泰坦|多少|拿到|在哪/.test(text)&&!/(?:哈迪斯|哈|hades)\s*(2|二|II)|二代/i.test(text)){
      const picks=['盾1','弓2'].map(k=>docs.find(d=>!d.obsolete&&d.game===1&&d.title==='新手通关六套思路'&&d.section.startsWith(k)));
      if(picks.every(Boolean))return '群攻略 · 哈1 · 新手通关六套思路\n'+picks.map(d=>d.section.split(' ')[0]+'：'+d.text).join('\n');
    }
    const explicit=/群文件|资料|攻略|石头|手册|旧版|历史版本|面板|锤子分析|过时|抢先体验|\bea\b/i.test(text);
    if(!explicit&&(/群友|大家|群里|历史|名人堂|截图|战绩|实战案例/.test(text)||!(/好感|伴偶|速刷|开荒|加点|配装|锤子|选锤|镜子|圣镜|极端措施|\bbd\b|祝福前置/i.test(text)||weapon&&/怎么玩|怎么配|怎么选|推荐/.test(text))))return null;
    const old=archived(text),gate=archivedGateName(text);
    const game=/(哈迪斯|哈|hades)\s*(2|二|II)|二代|双刀|法杖|火炬|月石斧|头骨|黑甲|战衣|恐惧|[杖刀炬斧][1234一二三四]/i.test(text)?2:1;
    const q=simplify(text), terms=grams(q);
    if(!terms.length)return null;
    if(game===2&&/^(?:全部)?祝福(?:前置)?$/.test(q))return '请补充祝福全名，例如「查资料 哈2 灭世风暴前置」。群文件里的二代祝福表是早期版本。';
    const weap=weapon?.replace(/^黑(?=\d)/,'甲').replace(/^骷(?=\d)/,'头');
    const result=[];
    for(const d of docs) {
      if(d.game!==game||(!old&&d.obsolete))continue;
      if(gate&&(!d.obsolete||d.section.trim()!==gate+' 祝福前置'))continue;
      if(weap&&!d.h.includes(weap)&&!d.sec.includes(weap)&&!d.body.includes(weap)){
        if(!(/面板|锤/.test(text)&&/锤|面板/.test(d.h)&&d.sec.startsWith(weap[0]+' '))&&!(game===2&&weap[0]==='杖'&&d.sec.includes('法杖')))continue;
      }
      if(/好感|伴偶|面板/.test(q)&&!['好感','伴偶','面板'].filter(x=>q.includes(x)).every(x=>(d.h+d.sec+d.body).includes(x)))continue;
      if(q.includes('锤')&&!/锤|改造/.test(d.h+d.sec+d.body))continue;
      if(q.includes('圣镜')&&!/圣镜|加点/.test(d.h+d.sec+d.body))continue;
      if(/解锁|开启|唤醒/.test(q)&&!/解锁|开启|唤醒|开锁|前置/.test(d.sec+d.body))continue;
      if(/怎么获得|怎么获取/.test(text)&&!/获得|获取|收集|解锁|前置/.test(d.sec+d.body))continue;
      if(q.includes('圣镜')&&weap&&!/圣镜|加点/.test(d.sec+d.h)&&!/死里逃生|百折不挠|沸腾之血|冥河之魂|地狱之魂/.test(d.body))continue;
      if(/契约|誓约/.test(q)&&!/契约|誓约/.test(d.sec+d.body))continue;
      const matched=terms.filter(t=>(d.sec+' '+d.h+' '+d.body).includes(t));
      if(!matched.length)continue;
      let score=0;
      if(beginner&&!/面板|锤|解锁|好感|圣镜/.test(q)&&weap&&d.title==='新手通关六套思路'&&d.sec.includes(weap))score+=25;
      for(const t of matched)score+=d.sec.includes(t)?7:d.h.includes(t)?5:1;
      if(d.sec.includes(q))score+=10;
      if(d.h.includes(q))score+=5;
      if(weap&&d.h.startsWith(weap+' bd'))score+=7;
      if(weap&&/投弹|投|圣镜|手法/.test(q)&&d.h.includes('投弹对比'))score+=10;
      if(/面板|锤/.test(q)&&/锤|面板/.test(d.h)&&d.sec.startsWith(weap?.[0]||q[0]))score+=20;
      if(weap&&/锤/.test(q)&&/锤/.test(d.h)&&d.sec.includes(weap))score+=10;
      if(weap&&d.title.includes('石头配装图')&&d.sec.includes(weap)&&!q.includes('圣镜'))score+=9;
      if(/手法/.test(q)&&d.sec.includes('手法'))score+=10;
      if(/(好感|伴偶)/.test(q)&&!matched.some(t=>!['好感','伴偶','解锁'].includes(t))&&/尼克斯|卡戎|杜莎|塔纳托斯|雅典娜|阿喀琉斯/.test(q))continue;
      if(game===2&&!old&&d.obsolete&&!explicit)continue;
      if(/圣镜/.test(q)&&!weap&&d.sec.includes('加点总结'))score+=10;
      if(/解锁/.test(text)&&!d.sec.includes('解锁'))score-=9;
      if(old&&d.obsolete)score+=10;
      if(d.obsolete&&!old)score-=3;
      if(score>1)result.push({score,d});
    }
    result.sort((a,b)=>b.score-a.score);
    if(!result.length)return explicit&&/群文件|资料/.test(text)?'群文件里暂时没查到对应条目。可以加上游戏代数、武器形态或祝福全名。':null;
    const d=result[0].d;
    const note=d.obsolete?'旧版本，仅供参考':d.corrected?'已按本机游戏修订':/202[0-3]|1\.0\b|1\.36447/.test(d.title)?'早年攻略，数值以当前游戏为准':'';
    const title='群攻略 · 哈'+d.game+' · '+d.title+(note?'（'+note+'）':'')+'\n'+d.section;
    let answer=d.text.trim();
    if(weap&&d.title==='全锤子分析'&&d.section.startsWith(weap[0]+' ')){
      const lines=answer.split(/(?<=[。！？])/u).filter(t=>{
        const refs=simplify(t).match(/[剑弓拳炮盾矛][1-4]/gu);
        return !refs||refs.includes(weap);
      });
      if(!lines.join('').trim())return null;
      answer=weap+' · 本武器通用锤子参考，实际可选项还受形态和前置限制。\n'+lines.join('');
    }
    if(answer.length>390){
      const cut=answer.slice(0,390);
      const n=Math.max(cut.lastIndexOf('。'),cut.lastIndexOf('\n'));
      answer=cut.slice(0,n>=150?n+1:380)+'…';
    }
    return title+'\n'+answer;
  };
}
