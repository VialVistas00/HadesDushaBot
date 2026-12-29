/** Online adaptation is confined to ordering existing retrievers. No prompt, code,
 * weights, trusted evidence, access policy or QQ actions can be changed here. */
import fs from 'node:fs';
import {revisit} from './v3-revisit.js';
import path from 'node:path';
import { createHash, randomBytes } from 'node:crypto';

export const HOUR=3600000, DAY=24*HOUR;
export const ROUTES=['runs','guides','experience'];
export const keyOf=s=>createHash('sha256').update(s).digest('hex').slice(0,16);
function atomic(file,object){
  const tmp=file+'.'+process.pid+'.'+randomBytes(4).toString('hex')+'.tmp';
  try{
    fs.writeFileSync(tmp,JSON.stringify(object),{encoding:'utf8',mode:0o600,flag:'wx'});
    fs.renameSync(tmp,file);
  } finally {try{fs.unlinkSync(tmp)}catch{}}
}
export const policyKey=i=>[i.game||0,i.intent,i.level!=null?'level':'general',
 /镜子|圣镜/.test(i.normalized)?'mirror':/锤/.test(i.normalized)?'hammer':/面板/.test(i.normalized)?'panel':/契约|誓约/.test(i.normalized)?'pact':i.weapon?'weapon':'topic'].join('.');
const sourceNames=[...ROUTES,'kb','none','live','fallback','image','supplement'];
const pickScore=value=>Number.isFinite(value)?Math.max(0,Math.min(100,Math.round(value))):0;
const issueCodes=a=>Array.isArray(a)?a.filter(s=>typeof s==='string'&&/^[a-z_]{2,36}$/.test(s)).slice(0,24):[];
const dims=['accuracy','relevance','completeness','utility','context','style'];
const stageNames=new Set(['unrelated','verified','generated','model_selected','model_abstain','no_cards','scope','missing_field','generation_rejected','ambiguous','deferred','unconfirmed','silent','binding_rejected','other']);
const safeStages=t=>Array.isArray(t.stages)?t.stages.filter(x=>stageNames.has(x)).slice(0,2):[];
function sanitize(t){
  // Only parseIntent's fixed vocabulary is passed as topic by the caller.
  const topic=typeof t.topic==='string'&&t.topic.length<=100&&!/[@<>\[\]\r\n]|\d{5}|QQ|微信|账号|电话|密码|https?:/i.test(t.topic)?t.topic:'未分类游戏问题';
  return {
    id:t.id,at:t.at,key:t.key,topic,...(safeStages(t).length?{stages:safeStages(t)}:{}),version:Number.isSafeInteger(t.version)?t.version:0,
    status:['sent','cancelled','failed','blocked','suppressed'].includes(t.status)?t.status:'failed',
    source:sourceNames.includes(t.source)?t.source:'none',score:pickScore(t.score),baseScore:pickScore(t.baseScore),
    dimensions:Object.fromEntries(dims.map(k=>[k,pickScore(t.dimensions?.[k])])),
    issues:issueCodes(t.issues),error:issueCodes([t.error])[0]||'',improved:t.improved===true,
    candidates:(t.candidates||[]).filter(c=>sourceNames.includes(c.source)).slice(0,10).map(c=>({
      source:c.source,score:pickScore(c.score),safe:c.safe===true,issues:issueCodes(c.issues)})),
    ...(t.positive?{positive:true}:{}),...(t.negative?{negative:true}:{}),...(t.clarify?{clarify:true}:{})
  };
}
const classifications=new Set(['specific','generic','abstain','off_topic','unclear','skipped']);
const flagged=t=>['off_topic','generic','abstain'].includes(t.assessment);
const eligible=e=>e.status==='sent'&&!['image','supplement','fallback'].includes(e.source)&&!e.error;
const summary=(turns,now,ms)=>{
  const active=turns.filter(t=>t.at>=now-ms), delivered=active.filter(t=>t.status==='sent');
  const scored=delivered.filter(t=>!['image','supplement'].includes(t.source));
  // Count actual service calls; no raw rewrites, question text or user IDs.
  const tally={},problems=new Map(),sources={},modelPath={};
  for(const t of active){
    for(const stage of safeStages(t))modelPath[stage]=(modelPath[stage]||0)+1;
    tally[t.status]=(tally[t.status]||0)+1;
    sources[t.source]=(sources[t.source]||0)+1;
    const issues=new Set([...t.issues,...(flagged(t)&&t.source!=='fallback'?['review_'+t.assessment]:[]),...(t.negative?['negative_feedback']:[]),...(t.error?[t.error]:[]),...(t.status==='failed'?['send_failed']:[])]);
    for(const issue of issues){
      const id=t.topic+'|'+issue;
      const item=problems.get(id)||{topic:t.topic,issue,count:0,last:t.at};
      item.last=Math.max(item.last,t.at);item.count++;problems.set(id,item);
    }
  }
  return {total:active.length,delivery:tally,sources,modelPath,
    meanScore:scored.length?Math.round(scored.reduce((a,t)=>a+t.score,0)/scored.length):null,
    assessed:delivered.filter(t=>t.assessment&&t.assessment!=='skipped').length,
    modelFlags:delivered.filter(t=>flagged(t)&&t.source!=='fallback').length,
    low:scored.filter(t=>t.score<75).length,
    improved:delivered.filter(t=>t.improved).length,
    negative:delivered.filter(t=>t.negative).length,
    positive:delivered.filter(t=>t.positive).length,
    thumbsUp:delivered.filter(t=>t.vote==='thumbs_up').length,
    thumbsDown:delivered.filter(t=>t.vote==='thumbs_down').length,
    clarified:delivered.filter(t=>t.clarify).length,
    problems:[...problems.values()].sort((a,b)=>b.count-a.count||b.last-a.last).slice(0,40)};
};

// Replay the actual scored alternatives from prior turns. A switch is always
// conditional: the challenger must still pass all hard checks on the new turn.
export function replay(turns,route){
  const signatures=new Set(),days=new Set();
  let wins=0,losses=0,improvement=0,confirmed=0;
  for(const t of turns){
    const candidate=t.candidates.find(c=>c.source===route&&c.safe);
    if(!eligible(t))continue;
    if(t.source===route&&t.negative){losses++;continue}
    if(flagged(t)||!candidate||candidate.score<75)continue;
    if(t.source===route&&t.positive)confirmed++;
    const gain=candidate.score-t.baseScore;
    if(gain<0){losses++;continue}
    if(gain>=10&&t.source===route&&!t.negative&&!signatures.has(t.topic)){
      signatures.add(t.topic);wins++;improvement+=gain;days.add(Math.floor(t.at/HOUR));
    }
  }
  return {route,wins,losses,confirmed,improvement,pass:wins>=3&&losses===0&&days.size>=2};
}

export function createLedger(root,group,{clock=Date.now,schedule=true,warn=()=>{},canPromote=()=>true,lookup=null}={}){
  const folder=path.join(root,'review-'+keyOf(String(group)));
  fs.mkdirSync(folder,{recursive:true});
  const file=path.join(folder,'state.json'),reportFile=path.join(folder,'report.json');
  const initial=()=>({schema:3,version:0,turns:[],rules:{},cooldown:{},history:[],lastAudit:0,lastDay:0});
  const state=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):initial();
  if(state.schema!==3||!Array.isArray(state.turns)||!state.rules||!state.cooldown||!Array.isArray(state.history))throw Error('Bad review state');
  let dirty=false,timeout;
  function trim(now){
    state.turns=state.turns.filter(t=>now-t.at<30*DAY).slice(-3000);
    state.history=state.history.slice(-80);
    for(const [key,until] of Object.entries(state.cooldown))if(now>=until)delete state.cooldown[key];
  }
  function flush(){
    clearTimeout(timeout);timeout=null;
    if(!dirty)return;
    try{atomic(file,state);dirty=false}catch{warn('review_write_failed')}
  }
  function changed(){
    dirty=true;
    if(!timeout){timeout=setTimeout(flush,250);timeout.unref()}
  }
  function transition(key,route,why,now,test=null){
    if(route&&!ROUTES.includes(route))return;
    const prior=state.rules[key]?.route||null;
    if(prior===route)return;
    state.version++;
    state.history.push({version:state.version,at:now,key,prior,route,why,test});
    if(!route){
      delete state.rules[key];state.cooldown[key]=now+7*DAY;
    }else state.rules[key]={route,at:now,version:state.version,expires:now+14*DAY};
    changed();
  }
  function check(key,now){
    const rule=state.rules[key];
    if(!rule)return;
    const turns=state.turns.filter(t=>t.key===key&&t.version===rule.version&&t.at>=rule.at&&t.source===rule.route&&t.status==='sent').slice(-12);
    if(now>=rule.expires)transition(key,null,'expired',now);
    else if(turns.filter(t=>t.negative&&t.confidence==='high'||t.score<75).length>=2)transition(key,null,'regression',now);
  }
  function snapshot(now=clock()){
    return structuredClone({schema:3,generated:now,version:state.version,rules:state.rules,cooldown:state.cooldown,
      hour:summary(state.turns,now,HOUR),day:summary(state.turns,now,DAY),week:summary(state.turns,now,7*DAY),
      candidates:state.turns.filter(t=>now-t.at<7*DAY&&eligible(t)&&t.positive&&!t.negative&&!t.clarify&&!flagged(t)&&t.score>=90&&!t.issues.length)
        .slice(-50).map(({topic,source,score})=>({topic,source,score})),changes:state.history.slice(-20)});
  }
  function audit({now=clock(),daily=false}={}){
    trim(now);
    for(const key of Object.keys(state.rules))check(key,now);
    const day=Math.floor((now+8*HOUR)/DAY);
    if(daily||day>state.lastDay){
      const cases=state.turns.filter(t=>now-t.at<=7*DAY&&t.at<=now-10*60000);
      for(const key of new Set(cases.map(t=>t.key))){
        if(state.rules[key]||state.cooldown[key]||!/^([012])\.(build|strategy|guide|run)\./.test(key))continue;
        const sample=cases.filter(t=>t.key===key);
        const best=ROUTES.map(route=>replay(sample,route)).filter(r=>r.pass).sort((a,b)=>b.improvement-a.improvement)[0];
        if(best&&canPromote(key,best.route))transition(key,best.route,'passed_replay',now,best);
      }
      state.lastDay=day;
    }
    state.lastAudit=now;changed();flush();
    const report=snapshot(now);
    if(lookup&&(daily||!state.recheckedAt||now-state.recheckedAt>=HOUR)){
      try{
        const review=revisit(state.turns,{lookup,now});
        atomic(path.join(folder,'recheck.json'),review);
        state.recheckedAt=now;
        changed();
      }catch{warn('topic_recheck_failed')}
    }
    try{atomic(reportFile,report)}catch{warn('report_write_failed')}
    return report;
  }
  function preference(key,now=clock()){
    check(key,now);
    const r=state.rules[key];
    if(!r||!ROUTES.includes(r.route)||!Number.isFinite(r.expires)||now>=r.expires)return null;
    const change=state.history.findLast(c=>c.key===key);
    if(!change||change.at!==r.at||r.at>now||change.version!==r.version||change.route!==r.route||change.why!=='passed_replay'||
       !change.test?.pass||change.test.route!==r.route||r.expires>change.at+14*DAY||!canPromote(key,r.route))return null;
    return {...r};
  }
  function record(turn){
    if(!turn||!turn.id||!Number.isFinite(turn.at)||typeof turn.key!=='string'||state.turns.some(t=>t.id===turn.id))return;
    state.turns.push(sanitize(turn));
    if(state.turns.length>3000)trim(clock());
    check(turn.key,clock());changed();
  }
  function feedback({id,kind,reason,confidence,explicit}){
    const t=state.turns.findLast(t=>t.id===id);
    if(!t||t.status!=='sent'||!['positive','negative','clarify'].includes(kind))return;
    if(explicit){
      if(t.vote||!['positive','negative'].includes(kind)||reason!==(kind==='positive'?'thumbs_up':'thumbs_down'))return;
      t.vote=reason;
    }
    t[kind]=true;
    if((kind==='negative'&&!(t.confidence==='high'&&t.feedbackReason&&!['rephrase','follow_up','clarify'].includes(t.feedbackReason)))||(kind==='clarify'&&!t.negative)){
      t.feedbackReason=issueCodes([reason])[0]||kind;
      t.confidence=confidence==='high'?'high':'medium';
    }
    check(t.key,clock());changed();
  }
  function assess(id,label){
    if(!classifications.has(label))return;
    const turn=state.turns.findLast(t=>t.id===id);
    if(!turn||turn.status!=='sent'||turn.assessment)return;
    turn.assessment=label;
    changed();
  }
  function guardPolicies(approved){
    if(!Array.isArray(approved))return;
    for(const [key,rule] of Object.entries(state.rules)){
      if(!approved.includes(key+':'+rule.route))transition(key,null,'canary_failed',clock());
    }
    flush();
  }
  function rollback(key){
    if(typeof key!=='string'||!Object.hasOwn(state.rules,key))return false;
    transition(key,null,'manual',clock());flush();return true;
  }
  let timer;
  if(schedule){
    const tick=()=>{
      try {
        const now=clock();
        const control=path.join(folder,'rollback.json');
        if(fs.existsSync(control)){
          let req={};
          try{req=JSON.parse(fs.readFileSync(control,'utf8'))||{}}catch{warn('review_bad_control')}
          if(req.version===state.version){
            if(req.key==='*'){for(const k of Object.keys(state.rules))rollback(k)}
            else rollback(req.key);
          }
          fs.renameSync(control,control+'.applied');
        }
        if(now-state.lastAudit>=HOUR||Math.floor((now+8*HOUR)/DAY)>state.lastDay||state.turns.at(-1)?.at>state.lastAudit&&now-state.lastAudit>60000)audit({now});
        else flush();
      }catch{warn('review_tick_failed')}
    };
    tick();timer=setInterval(tick,60000);timer.unref();
    process.once('exit',flush);
  }
  return {record,feedback,assess,guardPolicies,preference,audit,rollback,snapshot,flush,folder,
    close(){clearInterval(timer);process.off('exit',flush);flush()}};
}
