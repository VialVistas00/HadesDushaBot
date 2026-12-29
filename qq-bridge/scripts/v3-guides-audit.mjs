// Offline guide audit. Read fixture metadata only to decide coverage; do not
// grade a missing source as a retrieval miss. All queries are synthetic.
import fs from 'node:fs';
import path from 'node:path';
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';

const [state,cardDir]=process.argv.slice(2);
if(!state)throw Error('Usage: node v3-guides-audit.mjs FIXTURE [V5_DIR]');
const group=String(JSON.parse(fs.readFileSync(path.join(state,'hades-group.json'),'utf8').replace(/^\uFEFF/,'')));
if(!/^\d+$/.test(group))throw Error('Invalid fixture');
const guides=JSON.parse(fs.readFileSync(path.join(state,'brain-v2','guides-'+group+'.json'),'utf8'));
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/\s+/g,'')
  .replace(/([剑矛盾弓拳炮])([一二三四])/g,(_,w,n)=>w+('一二三四'.indexOf(n)+1))
  .replace(/倪克斯/g,'尼克斯').replace(/好感度/g,'好感').replace(/夜之圣镜/g,'镜子');
const docs=guides.map(d=>({...d,head:norm(d.title+' '+d.section),body:norm(d.text)}));
const questions=[];
function add(kind,q,ref,focus,old=false){
  const covered=docs.some(d=>d.game===(old?2:1)&&!!d.obsolete===old&&ref(d));
  questions.push({q,kind,covered,focus,old});
}
const hammerNames={
 剑:/双刃击剑|剑气逼人|破甲重剑|咒诅斩击|聚财一击|阴刀暗剑|剑震|至高无上|极速砍杀/,
 盾:/蓄势待发|骤然突袭|破甲冲击|牛魔猛冲|爆裂回旋|乾坤一掷|不屈之盾|锐不可当/,
 矛:/暴雨突刺|三重刺击|锯齿尖枪|爆裂飞弹|贯力飞矛|青龙偃月|横扫千军|扫击/,
 弓:/双箭并进|一箭三矢|爆裂之箭|致命齐射|箭如雨下|透甲排箭|连珠箭发|连锁射击/,
 拳:/无影长拳|破甲摆拳|巨人怒拳|蓄力勾拳|爆裂勾拳|裂天撼地|重拳猛击/,
 炮:/三发点射|连珠子弹|穿刺子弹|狂轰滥炸|火箭飞弹|人体炸弹|无尽弹匣|三重轰炸|死光/
};
const gameplay=/普攻|普通攻击|特攻|特殊攻击|投弹|冲刺|冲普|冲特|冲a|[爱雷海酒战慧冰猎][普特冲投]|祝福|双重|锤子|主攻|主特/;
for(const [w,hammer] of Object.entries(hammerNames))for(let n=1;n<=4;n++){
 const key=w+n, spoken=w+'一二三四'[n-1];
 const own=d=>d.head.includes(key);
 add('build',spoken+'配装攻略',d=>own(d)&&/配装|bd/.test(d.head)&&gameplay.test(d.body),
   (all,body)=>all.includes(key)&&gameplay.test(body));
 add('panel','查群文件 '+key+'的武器面板',d=>own(d)&&d.head.includes('面板'),
   (all,body)=>all.includes(key)&&/普攻|特攻|冲刺|冲撞|伤害/.test(body)&&/\d+/.test(body));
 // A family-level section can cover multiple forms; require a real hammer
 // example, not just a mention of the word "hammer" or a generic build.
 add('hammer',spoken+'锤子怎么选',d=>d.head.includes('锤')&&d.section.startsWith(w)&&hammer.test(d.body),
   (all,body)=>all.includes(w)&&hammer.test(body));
 add('hammer-alt','查资料 '+key+'选锤推荐',d=>d.head.includes('锤')&&d.section.startsWith(w)&&hammer.test(d.body),
   (all,body)=>all.includes(w)&&hammer.test(body));
 if(n===4)add('hidden','查攻略 '+spoken+'的解锁条件',d=>own(d)&&d.head.includes('解锁'),
   (all,body)=>all.includes(key)&&/解锁|开启|泰坦|形态|对话|唤醒/.test(body));
}
// A result in the right family can still answer a different hammer or cast.
// Probe sections the fixture actually contains, with deliberately terse wording.
for(const [key,name] of [
 ['剑1','双刃击剑'],['剑2','咒诅斩击'],['剑3','剑震四方'],['剑4','阴刀暗剑'],
 ['弓1','双箭并进'],['弓2','透甲排箭'],['弓3','连珠箭发'],['弓4','箭无虚发'],
 ['盾1','蓄势待发'],['盾2','牛魔猛冲'],['盾3','爆裂回旋'],['盾4','乾坤一掷'],
 ['炮1','三发点射'],['炮2','火箭飞弹'],['炮4','无尽弹匣'],
 ['拳1','无影长拳'],['拳2','破甲摆拳'],['拳3','蓄力勾拳'],['拳4','巨人怒拳'],
 ['矛1','爆裂飞弹'],['矛2','锯齿尖枪'],['矛3','横扫千军'],['矛4','青龙偃月']
]){
 add('specific-hammer','查攻略 '+key+'的锤子'+name+'值得拿吗',
   d=>d.title.includes('锤')&&d.section.startsWith(key[0])&&d.body.includes(name),
   (all,body)=>all.includes(key[0])&&body.includes(name));
}
for(const god of '雷海慧爱战猎酒冰'){
 const cast=god+'投';
 add('cast-focus','查群文件 盾四'+cast+'怎么配',
  d=>d.head.includes('盾4')&&d.head.includes(cast),all=>all.includes('盾4')&&(all.includes(cast)||all.includes(god+'神投弹')));
}
for(const name of ['地狱之魂','冥河之魂','无情抽身','沸腾之血','死里逃生','百折不挠','逆天改命','掌上明珠','尚方宝剑']){
 add('mirror-focus','查资料 镜子'+name+'怎么选',d=>d.head.includes('镜子')&&d.head.includes(name),all=>all.includes(name));
}
for(const name of ['宙斯','波塞冬','雅典娜','阿瑞斯','阿尔忒弥斯','赫尔墨斯','倪克斯','卡戎','塔纳托斯','墨纪拉','杜莎','阿喀琉斯','俄耳甫斯','欧律狄刻','西西弗斯','刻耳柏洛斯']){
 const character=norm(name);
 add('bond','查资料 '+name+'好感度怎么解锁',d=>d.head.includes(character)&&d.head.includes('好感'),
   (all,body)=>all.includes(character)&&/好感|心|对话|交谈|触发|解锁|蜜露|仙酒|赠送|任务|剧情/.test(body));
}
for(const [subject,keywords,detail] of [
 ['极端措施4一阶段',/极端措施4.*一阶段/,/投矛|横扫|骷髅/],
 ['极端措施4二阶段回血',/极端措施4.*二阶段/,/罐子|回血/],
 ['极端措施4三阶段',/极端措施4.*三阶段/,/隐形|激光|投矛/],
 ['九头蛇不同颜色',/九头蛇.*颜色/,/绿色?|蓝色?|橙色?/],
 ['忒休斯神援',/忒休斯.*神援/,/半血|冰圈|地面/],
 ['牛头人冲撞',/牛头人.*冲撞/,/墙|剑气/],
 ['卡戎地波',/卡戎.*地波/,/冲刺|地波/],
 ['新手镜子加点',/镜子.*加点/,/紫色|绿色|优先/],
 ['地狱之魂和冥河之魂',/地狱之魂.*冥河之魂/,/投弹|血石|冷却/],
 ['神力模式',/神力模式/,/减伤|设置/],
 ['钓鱼',/钓鱼/,/起竿|水域|钓竿|钓点/],
 ['盾四投弹手法',/盾4.*手法/,/冲撞|蓄力/],
 ['矛二投弹回弹',/矛2.*回弹/,/冥河|回收|冷却/]
])add('mechanics','查群文件 一代'+subject+'攻略',d=>keywords.test(d.head),
 (all,body)=>keywords.test(all)&&detail.test(body));
const gateNames=docs.filter(d=>d.game===2&&d.obsolete&&d.section.endsWith(' 祝福前置')).map(d=>d.section.split(' ')[0]);
for(const name of new Set([...gateNames,'天雷地火','灭世风暴','家传珍宝','弃王保后','电流主宰','神魂颠倒','蚀骨冰焰','阳光心态','炽烈光环','碎冰重击'])){
 add('early-gates','查群文件 哈二旧版'+name+'的前置',d=>d.head.includes(name)&&d.head.includes('前置'),
   (all,body)=>all.includes(name)&&/任选|至少|并且|前置/.test(body),true);
}
for(const name of ['法杖','双刀','火炬','月石斧','头骨','黑甲','潘神','摩罗斯']){
 add('early-build','查攻略 哈2旧版'+name+'配装',d=>d.head.includes(name)&&d.head.includes('配装'),
   (all,body)=>all.includes(name)&&/普攻|特攻|特技|冲刺|雷普|雷特|法阵|武器|蓄力|形态/.test(body),true);
}

const report={guides:docs.length,total:questions.length,covered:0,passed:0,skipped:0,guarded:0,uncovered:[],byKind:{},bySource:{},failures:[]};
const proof=cardDir?loadEvidence(cardDir):null;
const {learner,close}=regressionBrain(state);
try {
 const reviewer=createReviewer({group:42,lookup:learner.lookup,proof,schedule:false,
   ledger:{record(){},preference(){return null},feedback(){}},
   ask:async()=>({related:false,answer:'',evidence:{grounded:false,chars:0,retrieval:'none'}})});
 for(const [index,{kind,q,covered,focus,old}] of questions.entries()){
   const stat=report.byKind[kind]??={passed:0,covered:0,skipped:0};
   if(!covered){
    report.uncovered.push({kind,q});report.skipped++;stat.skipped++;
    if(kind!=='early-gates')continue;
   }else{report.covered++;stat.covered++;}
   const event={self_id:1,user_id:index+10,message_id:index+1,message_type:'group',group_id:42,
    message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
   const initial=await learner(event);
   let answer='';
   const entry=await reviewer.reply({event,question:q,initial,send:async s=>{answer=s;return {ok:true}}});
   const source=entry?.source||'none';
   if(!covered){
    const target=q.split('旧版')[1].split('的前置')[0];
    if(source==='fallback'&&entry.status==='sent'&&answer.includes(target)&&answer.includes('没有找到')&&!/任选|至少拿/.test(answer))report.guarded++;
    else report.failures.push({kind,q,source,issue:'unsupported-gate'});
    continue;
   }
   report.bySource[source]=(report.bySource[source]||0)+1;
   const all=norm(answer),body=norm(answer.split('\n').slice(2).join(''));
   const issue=source!=='guides'?'route':entry.status!=='sent'?'delivery':old&&!/旧版|早期|抢先体验/.test(all)?'version':
     !old&&/旧版本|已过时/.test(all)?'stale':!focus(all,body)?'focus':null;
   if(issue)report.failures.push({kind,q,source,issue});
   else {report.passed++;stat.passed++}
 }
 if(proof){
  report.versionTurns=0;report.sourceTurns=0;
  const cases=[['室内温度','碎冰重击','锤击奔行'],['送终之火','炽烈光环','盟约打击'],
               ['碎冰重击','碎冰重击',null],['炽烈光环','炽烈光环',null]];
  for(const [index,[original,current,term]] of cases.entries()){
   const historical='查群文件 哈二旧版'+original+'的前置';
   for(const question of [historical,'那现在呢','再查旧版']){
    const event={self_id:1,user_id:3000+index,message_id:5000+ ++report.versionTurns,message_type:'group',group_id:42,
      message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
    let answer='';
    const entry=await reviewer.reply({event,question,initial:await learner(event),send:async text=>{answer=text;return {ok:true}}});
    const ok=question==='那现在呢'?answer.includes('「'+current+'」每组至少')&&(!term||answer.includes('仅按神祇组合')):
      term?entry?.source==='guides'&&answer.includes(term)&&answer.includes(original):
      entry?.source==='fallback'&&answer.includes('没有找到「'+original+'」');
    if(!ok||entry?.status!=='sent')report.failures.push({kind:'version-switch',original,question});
    const cite={...event,message_id:6000+ ++report.sourceTurns,message:[event.message[0],{type:'text',data:{text:'出处呢'}}]};
    let sourceText='';
    await reviewer.reply({event: cite,question:'出处呢',send:async text=>{sourceText=text;return {ok:true}}});
    const cited=question==='那现在呢'?sourceText.includes(current)&&sourceText.includes('TraitData.lua')&&
      sourceText.includes(current==='炽烈光环'?'448':'511')&&(!term||sourceText.includes('神祇组合')):
      sourceText.includes(original)&&sourceText.includes('旧版')&&!sourceText.includes('TraitData')&&
      (term?sourceText.includes('旧版图鉴'):sourceText.includes('没有'));
    if(!cited)report.failures.push({kind:'version-source',original,question});

   }
  }
 }
 await reviewer.drain();
}finally{close()}
console.log(JSON.stringify(report,null,2));

if(report.failures.length)process.exitCode=1;
