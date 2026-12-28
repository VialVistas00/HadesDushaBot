// Spaced retrieval practice. The probes have no live ledger, network, QQ sender or judge.
import fs from 'node:fs';
import path from 'node:path';
import {createReviewer} from './v3-review.js';
import {digest,loadChecks,revisedGuide} from './v31-editions.js';

const HOUR=3600000, days=[1,3,7,14];
const suffixes={
 effect:['有什么效果','具体有什么作用','是干嘛用的'],
 number:['各品质伤害','各品质的伤害分别是多少','不同稀有度伤害是多少'],
 duo:['双重祝福前置是什么','要先拿哪些祝福','的前置祝福有哪些'],
 identity:['指哪个形态','说的是哪把武器的形态','指的是谁的形态'],
 cost:['升满要多少泰坦血','满级一共得用几滴泰坦之血','拉满要几滴血'],
 materials:['需要哪些材料','都需要哪些材料','要用到什么材料'],
 weapon:['有哪些专属和互斥强化','专属和互斥锤有哪些','有哪些专属锤和冲突锤'],
 unlock:['怎么解锁','该怎么才能解锁','解锁要满足哪些条件'],
 relock:['为什么又锁了','怎么又被锁上了','为啥重新锁住了'],
 surface:['怎么办','怎么处理','该如何解决'],
 bond:['怎么解心锁','好感锁该怎么开','怎么才能解开心锁']
};
const checkpoints=[
 ['远古印记需要多少黑暗',/3142/,/8888/],['西西弗斯的判决书要几钻',/4 颗钻石/,/10.*钻石/],
 ['一代首次遇到冰神需要通关吗',/进过最终首领房间/,/必须通关/],
 ['哈1关羽怎么解锁',/5 个非初始形态/,/5 种武器/],['哈1虚弱减伤多少',/30%/,/50%/],
 ['哈二灭世风暴前置',/冰雹风暴/,/旧版本/],['查攻略哈2战衣',/湿婆/,/旧版本/],
 ['哈2法杖',/阿努比斯/,/旧版本/]
];
const key=q=>q.normalize('NFKC').replace(/\s+|[?！!。]+$/gu,'');
export function plan(cards){
  const owners=new Map();
  const deck=cards.map((r,i)=>{
    const g=r.game==='hades1'?1:2,group=r.intent==='cost'&&g===2?'materials':r.intent;
    const [first,...other]=suffixes[group];
    const lead='哈'+g+r.names[0];
    const variants=other.map(s=>lead+s);
    for(const v of variants)owners.set(key(v),owners.has(key(v))?-1:i);
    return {q:lead+first,variants,expected:(g===1?'【一代】':'【二代】')+r.answer,
      pairHeader:'哈'+g+' · ',label:'「'+r.names[0]+'」',pairBody:r.answer.replace('「'+r.names[0]+'」','')};
  });
  for(const [i,d] of deck.entries())d.variants=d.variants.filter(q=>owners.get(key(q))===i);
  return deck;
}
function read(file){try{return JSON.parse(fs.readFileSync(file,'utf8'))}catch{return null}}
export function createStudy({root,cardDir,group,proof,clock=Date.now,busy=()=>false,warn=()=>{},manifestDir=root,persist=true}){
  const meta=loadChecks(manifestDir);
  if(!meta||!proof||!cardDir)throw Error('missing study baseline');
  const paths={'cards.json':path.join(cardDir,'cards.json'),'sources.json':path.join(cardDir,'sources.json'),
    'guides-ready.json':path.join(root,'guides-'+group+'.json'),'dynamic_audit.json':path.join(cardDir,'dynamic_audit.json')};
  const same=()=>Object.entries(paths).every(([k,p])=>fs.existsSync(p)&&digest(fs.readFileSync(p))===meta.inputs[k]);
  const reviewGuides=()=>{
    const docs=read(paths['guides-ready.json']);
    return Array.isArray(docs)&&docs.filter(x=>x.obsolete).length===(meta.summary.obsolete??0)&&
      docs.filter(x=>revisedGuide(x).corrected).length===(meta.summary.confirmed??0);
  };
  if(!same()||meta.summary?.cardStatus?.ok!==meta.summary?.cards||meta.summary?.sourceStatus?.ok!==meta.summary?.manifestFiles)throw Error('review baseline changed');
  const cards=read(paths['cards.json']);
  if(!cards?.length||cards.length!==meta.summary.cards)throw Error('study size mismatch');
  const deck=plan(cards),file=path.join(root,'study-progress-'+group+'.json');
  const signature=digest(JSON.stringify([meta.inputs,suffixes,checkpoints.map(c=>c.map(String)),3]));
  const old=persist?read(file):null;
  const records=old?.signature===signature&&Array.isArray(old.records)&&old.records.length===deck.length?old.records:deck.map(()=>({due:0,streak:0,learned:[]}));
  const learned=new Map();
  function matches(i,hit){return hit?.answer===deck[i].expected}
  function restore(i){
    const d=deck[i],r=records[i];
    if(!matches(i,proof.exact(d.q)))return;
    for(const n of r.learned)if(d.variants[n]&&!proof.exact(d.variants[n]))learned.set(key(d.variants[n]),i);
  }
  records.forEach((r,i)=>{if(r.learned.length)restore(i)});
  let active=true,lastCheck=0,checkpointAt=0,missed=[],running=null,timer,seq=0,closed=false;
  const enhanced={...proof,exact(q){
    const base=proof.exact(q);
    if(base||!active)return base;
    const i=learned.get(key(q));
    if(i==null)return null;
    const hit=proof.exact(deck[i].q);
    return matches(i,hit)?hit:null;
  }};
  const engine=createReviewer({group:42,proof:enhanced,lookup:()=>null,schedule:false,ask:async()=>({related:false}),
    ledger:{record(){},feedback(){},preference(){return null}}});
  async function exercise(q){
    const event={group_id:42,self_id:1,user_id:++seq+9,message_id:seq,message_type:'group',
      message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
    let output='';
    const res=await engine.reply({event,question:q,send:async s=>{output=s;return {ok:true}}});
    return res?.status==='sent'&&res.source==='kb'?output:'';
  }
  const status=()=>({version:'3.1',updated:clock(),active,baseline:meta.generated,total:deck.length,
    tested:records.filter(r=>r.due).length,passed:records.filter(r=>r.streak>0).length,
    retry:records.filter(r=>r.due&&!r.streak).length,due:records.filter(r=>r.due<=clock()).length,
    next:Math.min(...records.map(r=>r.due)),learned:learned.size,checks:checkpoints.length,checkpointAt,missed});
  function save(){
    if(!persist)return;
    fs.writeFileSync(file+'.tmp',JSON.stringify({signature,summary:status(),records}),{mode:0o600});
    fs.renameSync(file+'.tmp',file);
  }
  async function batch(limit){
    if(!active||closed||busy())return status();
    const now=clock();
    if(!lastCheck||now-lastCheck>=HOUR){
      lastCheck=now;
      try{active=same()&&reviewGuides()}catch{active=false}
      if(!active){learned.clear();warn('study_baseline_changed');save();return status()}
    }
    if(!checkpointAt||now-checkpointAt>=6*HOUR){
      missed=[];
      for(const [n,[q,yes,no]] of checkpoints.entries()){
        const text=await exercise(q);
        if(!yes.test(text)||no.test(text))missed.push(n);
      }
      checkpointAt=now;
      if(missed.length)warn('study_checkpoint_failed');
    }
    const work=records.map((r,i)=>i).filter(i=>records[i].due<=now)
      .sort((a,b)=>records[a].due-records[b].due).slice(0,limit);
    for(const i of work){
      if(closed||busy())break;
      const d=deck[i],r=records[i];
      let ok=matches(i,proof.exact(d.q))&&(await exercise(d.q))===d.expected;
      const promoted=[];
      for(const [n,q] of d.variants.entries()){
        const k=key(q);
        learned.delete(k);
        if(!ok)continue;
        const known=proof.exact(q);
        if(!known){
          learned.set(k,i);promoted.push(n);
        }
        const answer=await exercise(q);
        const pair=known?.evidence?.retrieval==='duo-v5'&&answer.startsWith(d.pairHeader)&&
          answer.split('\n')[0].endsWith(d.label)&&answer.includes(d.pairBody);
        if(answer!==d.expected&&!pair)ok=false;
      }
      if(!ok)for(const q of d.variants)learned.delete(key(q));
      r.learned=ok?promoted:[];
      r.streak=ok?Math.min(4,r.streak+1):0;
      r.due=now+HOUR*(ok?24*days[r.streak-1]:1);
      if(i%4===0)await new Promise(resolve=>setImmediate(resolve));
    }
    save();return status();
  }
  function run(limit=12){
    return running??=batch(limit).finally(()=>{running=null});
  }
  function start(){
    if(timer||closed)return;
    const tick=()=>run().catch(()=>warn('study_batch_failed'));
    timer=setInterval(tick,300000);timer.unref();return tick();
  }
  return {proof:enhanced,run,status,start,close(){closed=true;clearInterval(timer);engine.close()}};
}
