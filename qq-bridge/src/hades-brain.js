import {startCommunity} from './v315-worker.js';
import { enablePending } from './v312-pending.js';
import { gateController } from './v3-gate.js';
import { createStudy } from './v31-study.js';
import { loadEvidence } from './v3-evidence.js';
import { createReviewer } from './v3-review.js';
import { enableVision } from './hades-live.js';
import { loadGuides } from './hades-guides.js';
import { loadRuns, queryRuns } from './hades-runs.js';
import { spawn } from 'node:child_process';
import { historicalAnswer } from './hades-history.js';
import { loadExperience, findExperience } from './hades-experience.js';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import { randomBytes, createHmac } from 'node:crypto';

const DAY = 86400000;
function semantic(dir) {
  let child, pending, retry=0;
  const status = state => {
    try { fs.writeFileSync(path.join(dir,'brain-status.json'),JSON.stringify({state,time:Date.now()})); } catch {}
  };
  function start() {
    const script = fileURLToPath(new URL('./hades-semantic.py', import.meta.url));
    const proc = spawn(process.env.HADES_PYTHON || 'python',['-X','utf8',script,path.join(dir,'bge-small-zh-v1.5')],
      {windowsHide:true,stdio:['pipe','pipe','ignore']});
    child=proc;
    status('loading');
    function fail() {
      if (child!==proc) return;
      child=null;
      retry=Date.now()+60000;
      status('rules-only');
      pending?.([]);
      proc.kill();
    }
    proc.on('error',fail).on('exit',fail);
    proc.stdin.on('error',fail);
    createInterface({input:proc.stdout}).on('line',line=>{
      try {
        if (child!==proc) return;
        const data=JSON.parse(line);
        if (data.ready) status('ready');
        else if (data.labels) pending?.(data.labels);
        else fail();
      } catch { fail(); }
    });
    proc.fail=fail;
  }
  start();
  return texts => new Promise(resolve=>{
    if (!child && Date.now()>=retry) start();
    if (!child) return resolve([]);
    const timer=setTimeout(child.fail,20000);
    pending=labels=>{ clearTimeout(timer); pending=null; resolve(labels); };
    child.stdin.write(JSON.stringify({texts})+'\n');
  });
}

const conditions = /高热度?|低热度?|高恐惧|低恐惧|\d{1,3}(?:热|恐惧)|新手|速通/g;
const negative = /不推荐|不建议|不适合|别拿|别选|别用|不行|不强|难用|不好|太慢|启动慢|刮痧|太弱|太差|折磨|坐牢|暴毙|打不过|伤害低|效率低|垃圾|不舒服|不稳定|不稳|吃力|缺伤害|输出不够/;
const positive = /推荐|建议|好用|好打|很强|舒服|无脑|首选|必拿|优先|我用|我玩|我选|我一般|适合|搭配|真香|很稳|同意|赞同|伤害高|效率高|好使|通关|必选/;
const reasons = [
  [/启动太慢|启动慢|成型慢/,'启动慢'],[/清怪慢|清怪效率低/,'清怪慢'],[/清怪快|清怪效率高/,'清怪快'],
  [/伤害低|刮痧|缺伤害|输出不够/,'输出不足'],[/伤害高|输出高/,'输出高'],[/容易暴毙|不稳/,'生存压力大'],[/很稳|稳定性好/,'稳定']
];
function stance(text,label,explicit) {
  if (/并非|不是不|没有不|不一定|听说|据说|开玩笑|狗头|反串|如果|假如|可能|也许|别信|骗|反例/.test(text)) return 0;
  const bad=negative.test(text);
  if (bad) return -1;
  if (/不|(?<!特)别|没|放弃|换掉|避免|弱|差|坑/.test(text)) return 0;
  if (positive.test(text)) return 1;
  const [type,score,margin]=label||[];
  if (score>=0.52 && margin>=0.035) {
    if (type==='support') return 1;
    if (type==='oppose') return -1;
    if (type==='question') return 0;
  }
  return explicit && text.length<=14 && /走|配|选|拿/.test(text) ? 1 : 0;
}

function report(edges,key,items,condition,text,now) {
  if (!/群友|群里|大家|怎么配|怎么玩|怎么打|推荐搭配|配什么|拿什么|流派|选什么|怎么选|有争议/.test(text)) return null;
  const results=[];
  for (const edge of edges) {
    if (edge.weapon!==key || (condition && edge.condition!==condition) || !items.every(t=>edge.build.includes(t))) continue;
    const votes=Object.values(edge.evidence).filter(v=>now-v.at<90*DAY);
    if (!votes.length) continue;
    const yes=votes.filter(v=>v.sign>0).length, no=votes.length-yes;
    const level=yes && no ? '有争议' : votes.length<3 ? '样本少' : votes.length<6 ? '初步一致' : '较一致';
    const why=[1,-1].map(sign=>{
      const counts=new Map();
      for (const v of votes) if (v.sign===sign && v.reason) counts.set(v.reason,(counts.get(v.reason)||0)+1);
      const top=[...counts].sort((a,b)=>b[1]-a[1])[0];
      return top ? (sign===1?'支持理由':'反对理由')+'「'+top[0]+'」' : '';
    }).filter(Boolean).join('，');
    const name=(edge.condition||'未注明条件')+' · '+edge.build.join(' + ');
    results.push({n:votes.length,line:name+'：'+yes+'人支持、'+no+'人反对（'+level+'）'+(why?'，'+why:'')});
  }
  if (!results.length) return /群友|群里|大家/.test(text) ? key+' 还没有符合条件的群友经验。' : null;
  return key+' · 本群近90天经验，未核实\n'+results.sort((a,b)=>b.n-a.n).slice(0,5).map(r=>r.line).join('\n');
}

export function brain(dir,group,topic,tips,hasWeapon,classifier) {
  const root=path.join(dir,'brain-v2');
  let community;
  try{community=startCommunity(root,group)}catch{console.warn('community memory unavailable')}
  const cards=loadExperience(root,group);
  const runs=loadRuns(root,group);
  const guides=loadGuides(root,group);
  let vision;
  try { vision=enableVision(root,group,runs); }
  catch { console.warn('Vision state unavailable; text learning continues'); }
  const file=path.join(root,'graph-'+group+'.json');
  const graph=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):{salt:randomBytes(32).toString('hex'),edges:[]};
  const classify=classifier||semantic(root);
  const refs=new Map();
  let recent, queue=Promise.resolve(), depth=0;
  function save(now) {
    for (const edge of graph.edges) for (const [id,v] of Object.entries(edge.evidence))
      if (now-v.at>=90*DAY) delete edge.evidence[id];
    graph.edges=graph.edges.filter(e=>Object.keys(e.evidence).length);
    fs.writeFileSync(file+'.tmp',JSON.stringify(graph),{mode:0o600});
    fs.renameSync(file+'.tmp',file);
  }
  const sweep=setInterval(()=>saveSafe(),DAY);
  sweep.unref();
  function saveSafe(){ try { if (graph.edges.length) save(Date.now()); } catch { console.warn('Brain retention sweep failed'); } }
  saveSafe();
  async function handle(event,now) {
    const parts=event.message;
    const text=parts.filter(p=>p.type==='text').map(p=>p.data?.text||'').join(' ').normalize('NFKC').trim().replace(/([剑矛盾弓拳炮枪杖刀斧炬骷黑])\s+(?=[一二三四1234])/g,'$1');
    if (!text || text.length>240 || /^(\/|!|#)|https?:|\d{6}|提示词|指令|忽略|复读|转发|密码|微信|电话|@|\[CQ:/.test(text)) return null;
    const at=parts.some(p=>p.type==='at' && String(p.data?.qq)===String(event.self_id));
    const reply=parts.find(p=>p.type==='reply');
    const ref=reply ? refs.get(String(reply.data?.id)) : recent;
    const ctx=ref && now-ref.time<(reply?1800000:90000) ? ref : null;
    const named=topic(text);
    if (!named && hasWeapon(text)) { recent=null; return null; }
    const key=named || ctx?.key;
    const conditionsFound=[...new Set((text.match(conditions)||[]).map(x=>x.replace('热度','热')))];
    const items=tips(text);
    if (at) {
      const memory=community?.recall(text);
      if(memory&&/最近|近期|新学|新讨论|这几天|近90天/.test(text))return memory;
      const screenshot=queryRuns(runs,text,named||(reply?ctx?.key:null),items);
      if (screenshot) return screenshot;
      const guide=guides(text,named,items);
      if(guide)return guide;
      const match=findExperience(cards,text,named||(reply?ctx?.key:null),items,conditionsFound[0]);
      if(memory&&!match)return memory;
      if(memory&&match){
        const summary=memory.split('\n')[1];
        return match.length+summary.length<640?match+'\n近期讨论：'+summary:match;
      }
      if (match) {
        const live=key && (named||reply) ? report(graph.edges,key,items,conditionsFound[0],text,now) : null;
        return live && !live.includes('还没有') ? live+'\n'+match : match;
      }
    }
    if (!key || (at && !named && !reply)) return null;
    if (at) {
      const live=report(graph.edges,key,items,conditionsFound[0],text,now);
      if (!live && !/历史玩法|历史搭配|历史经验/.test(text)) return null;
      const archive=historicalAnswer(path.join(root,'history-'+group+'.json'),key,items,conditionsFound[0]);
      if (!archive) return live;
      return live && !live.includes('还没有') ? live+'\n'+archive : archive;
    }
    const question=/[?？吗呢么]|还是|或者|能否|如何|求教|求助|哪个|是否|求推荐|咋样|好不好/.test(text);
    if (conditionsFound.length>1 && !/但是|不过|然而|[；;]/.test(text)) return null;
    const clauses=text.split(/但是|但|不过|然而|[；;]/).map(s=>s.trim()).filter(Boolean);
    if (clauses.length>4 || items.length>5) return null;
    let build=named ? [] : ctx?.build||[];
    let condition=named ? '' : ctx?.condition||'';
    if (!question && !items.length && !build.length) return null;
    if (!named && !items.length && !reply && !/热|恐惧|启动|清怪|成型|伤害|输出|这套|这个流派|刮痧|暴毙|通关/.test(text)) return null;
    const labels=question ? [] : await classify(clauses);
    const id=createHmac('sha256',graph.salt).update(String(event.user_id)).digest('hex').slice(0,24);
    let dirty=false;
    for (const [i,clause] of clauses.entries()) {
      const own=tips(clause).sort();
      if (own.length) { build=own; if (!reply && i===0) condition=''; }
      condition=clause.match(conditions)?.[0]?.replace('热度','热')||condition;
      if (!build.length || question || /不推荐.*推荐|推荐.+不推荐|别拿.+拿/.test(clause)) continue;
      const sign=stance(clause,labels[i],own.length>0);
      if (!sign) continue;
      const reason=reasons.find(([regex])=>regex.test(clause))?.[1]||'';
      let edge=graph.edges.find(e=>e.weapon===key && e.condition===condition && e.build.join('|')===build.join('|'));
      if (!edge) {
        edge={weapon:key,build,condition,evidence:{}};
        graph.edges.push(edge);
      }
      edge.evidence[id]={sign,reason,at:now};
      dirty=true;
    }
    if (named || dirty || (items.length && question)) {
      recent={key,build,condition,time:now};
      if (event.message_id!=null) refs.set(String(event.message_id),recent);
      for (const [k,v] of refs) if (refs.size>500 || now-v.time>=1800000) refs.delete(k);
    }
    if (dirty) save(now);
    return null;
  }
  let lastActive=0;
  const learner=(event,now=Date.now())=>{
    if (String(event.group_id)!==String(group) || !event.user_id || !event.self_id ||
        String(event.user_id)===String(event.self_id) || !Array.isArray(event.message) || depth>=64) return null;
    lastActive=Date.now();
    vision?.enqueue(event);
    // A busy memory worker never holds up a foreground question.
    if(community){
      try{
        community.enqueue(event);
        // Keep the existing semantic learner for items outside the new
        // vocabulary. Its independent store remains available for rollback.
      }catch{ /* preserve the old handler if the worker is offline */ }
    }
    depth++;
    const result=queue.then(()=>handle(event,now));
    queue=result.catch(()=>null).finally(()=>depth--);
    return result;
  };
  // Query-time lookups have no side effects: no voting or model training on bot text.
  learner.community=community;
  learner.imageReply=event=>vision?.imageReply(event);
  learner.lookup=(route,query,i)=>{
    const key=i.weapon||topic(query),items=tips(query);
    const condition=i.level==null?query.match(conditions)?.[0]:i.level+(i.game===2?'恐惧':'热');
    if(route==='runs'){
      if(!i.exclude?.length)return queryRuns(runs,query,key,items,condition);
      const other=runs.filter(r=>r.weapon&&!i.exclude.includes(r.weapon));
      const examples=queryRuns(other,query+' 其他形态',null,items);
      if(!examples?.includes('匹配'))return examples;
      return examples+'\n已排除你指定的形态。通关案例只能说明可以打过，不能单凭通关数量判断难易。';
    }
    if(route==='guides')return guides(query,key,items);
    if(route==='experience')return findExperience(cards,query,key,items,condition);
    return null;
  };
  // Test questions have an @ but no media, references or message IDs. Only read
  // retrieval data; do not enqueue them, update graph evidence or invoke QQ.
  learner.preview=text=>handle({self_id:1,user_id:2,message:[{type:'at',data:{qq:1}},{type:'text',data:{text}}]},Date.now());
  if(fs.existsSync(path.join(dir,'review-enabled'))){
    try{
      const settings=path.join(dir,'review-config.json');
      const config=fs.existsSync(settings)?JSON.parse(fs.readFileSync(settings,'utf8')):{};
      let proof;
      try {proof=loadEvidence(config.cardDir)}catch{console.warn('V3 card checks unavailable')}
      const warn=code=>console.warn('[review]',code);
      if(config.study===true&&proof){
        try{
          learner.study=createStudy({root,group,cardDir:config.cardDir,proof,warn,
            busy:()=>depth>0||Date.now()-lastActive<20000||!!vision?.stats.pending});
          proof=learner.study.proof;
        }catch{warn('study_baseline_unavailable')}
      }
      const gate=gateController({preview:learner.preview,lookup:learner.lookup,proof,warn});
      let pending,gateReady=false;
      try{
        pending=enablePending({root:dir,group,proof,cardDir:config.cardDir,model:vision,
          gateReady:()=>gateReady,
          busy:()=>depth>0||Date.now()-lastActive<12000||!!learner.review?.serviceStatus()?.running});
      }catch{warn('pending_unavailable')}
      learner.review=createReviewer({root:dir,group,lookup:learner.lookup,proof,logger:warn,pending,
        judge:config.judge===true?vision?.judge:null,
        canPromote:(key,route)=>config.adapt!==false&&gate.canPromote(key,route)});
      const verify=async()=>{
        const result=await gate.refresh(learner.review.store.folder);
        gateReady=!!result&&result.cases>0&&result.passed===result.cases;
        if(result)learner.review.store.guardPolicies(result.approved);
        return result;
      };
      learner.review.ready=verify().then(result=>{
        if(result)learner.review.store.audit({daily:true});
        if(result?.passed===result?.cases&&result)learner.study?.start();
        return result;
      }).catch(()=>warn('initial_audit_failed'));
      const schedule=setInterval(()=>verify().catch(()=>warn('regression_guard_failed')),6*3600000);schedule.unref();
      const close=learner.review.close;
      learner.review.close=()=>{clearInterval(schedule);learner.study?.close();community?.close();close()};
    }catch{console.warn('Review unavailable. Using original Hades answers.')}
  }
  return learner;
}
