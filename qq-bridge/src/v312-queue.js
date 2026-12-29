// Private, single-bridge spool. Only aggregate counts belong in review reports.
// All transitions run synchronously, including the final check before a QQ send.
import fs from 'node:fs';
import path from 'node:path';
import {createHash,randomUUID} from 'node:crypto';
import {SENSITIVE_RE,normalizeSensitiveText} from './sensitive.js';
import {containsContact} from './v3-quality.js';

const MIN=60_000,HOUR=60*MIN;
const hash=(...args)=>createHash('sha256').update(JSON.stringify(args)).digest('hex');
const userOK=user=>typeof user==='string'&&/^[1-9]\d{0,19}$/.test(user);
const questionOK=q=>typeof q==='string'&&q.trim().length>0&&q.length<=300&&
  !containsContact(q)&&!SENSITIVE_RE.test(q)&&!/\[cq:|https?:|@|\d{6,}|[\u0000-\u001f]/i.test(q);
const canonical=q=>q.toLowerCase().replace(/\s+/g,'').replace(/[?!。]+$/u,'');
const fingerprint=(scope,user,q,self)=>hash(scope,user,canonical(q),self);

export function createPendingQueue({
  root,group,clock=Date.now,delayMs=MIN,holdMs=5*MIN,leaseMs=5*MIN,
  deferMs=MIN,retryMs=5*MIN,ttlMs=24*HOUR,cooldownMs=2*HOUR,
  maxPending=64,maxPerUser=3
}={}){
  const scope=hash(String(group));
  const dir=path.join(root,'pending-'+scope.slice(0,16));
  const file=path.join(dir,'private.json'),tmp=file+'.tmp';
  const messageKey=id=>id==null||id===''?null:hash(scope,'msg',String(id));
  const worker=randomUUID();
  function save(data){
    fs.mkdirSync(dir,{recursive:true,mode:0o700});
    try{
      fs.writeFileSync(tmp,JSON.stringify(data),{encoding:'utf8',flag:'wx',mode:0o600,flush:true});
      fs.renameSync(tmp,file);
    }finally{try{fs.unlinkSync(tmp)}catch{}}
  }
  function update(fail,fn){
    try{
      if(!group||!String(group).trim())return fail;
      // Discard an uncommitted write if a previous bridge process was interrupted.
      if(fs.existsSync(tmp))fs.unlinkSync(tmp);
      const before=fs.existsSync(file)?fs.readFileSync(file,'utf8'):'';
      if(!before&&fs.existsSync(file))return fail;
      const data=before?JSON.parse(before):{schema:1,scope,jobs:[],recent:[]};
      if(data.schema!==1||data.scope!==scope||!Array.isArray(data.jobs)||!Array.isArray(data.recent))return fail;
      const now=clock();
      if(!Number.isSafeInteger(now))return fail;
      data.jobs=data.jobs.filter(j=>j.expiresAt>now&&(!j.holdUntil||j.holdUntil>now));
      data.recent=data.recent.filter(j=>j.until>now);
      const result=fn(data,now);
      if((before||data.jobs.length||data.recent.length)&&before!==JSON.stringify(data))save(data);
      return result;
    }catch{return fail}
  }
  function enqueue({user,self,question,messageId,hold=false}={}){
    if(!['string','number'].includes(typeof user)||typeof question!=='string')return null;
    user=String(user);
    if(self!==undefined){
      if(!['string','number'].includes(typeof self)||!userOK(String(self)))return null;
      self=String(self);
      if(self===user)return null;
    }
    question=normalizeSensitiveText(question).replace(/\s+/gu,' ').trim();
    if(!userOK(user)||!questionOK(question)||!canonical(question))return null;
    const key=fingerprint(scope,user,question,self),msg=messageKey(messageId);
    return update(null,({jobs,recent},now)=>{
      if(recent.some(r=>r.key===key||msg&&r.msg===msg))return null;
      const old=jobs.find(j=>j.key===key||msg&&j.msg===msg);
      if(old)return !old.holdUntil&&old.key===key?{id:old.id,duplicate:true}:null;
      if(jobs.length>=maxPending||jobs.filter(j=>j.user===user).length>=maxPerUser)return null;
      const id=randomUUID();
      jobs.push({id,user,self,question,key,msg,attempts:0,createdAt:now,expiresAt:now+ttlMs,
        holdUntil:hold?now+holdMs:0,due:now+delayMs,leaseUntil:0});
      return {id,duplicate:false};
    });
  }
  function markReady(id){
    return update(false,({jobs},now)=>{
      const j=jobs.find(j=>j.id===id);
      if(!j?.holdUntil)return false;
      j.holdUntil=0;
      j.due=now+delayMs;
      return true;
    });
  }
  function claim(){
    return update(null,({jobs},now)=>{
      const job=jobs.filter(j=>!j.holdUntil&&j.due<=now&&j.leaseUntil<=now)
        .sort((a,b)=>a.due-b.due)[0];
      if(!job)return null;
      const {user,self,question,attempts,createdAt,expiresAt}=job;
      if(self!==undefined&&(!userOK(self)||self===user))return null;
      if(!userOK(user)||!questionOK(question)||job.key!==fingerprint(scope,user,question,self))return null;
      // Fence off an expired claimant, including a slow callback in this same process.
      if(job.leaseUntil)job.id=randomUUID();
      job.leaseUntil=now+leaseMs;
      job.worker=worker;
      return {id:job.id,user,self,question,attempts,createdAt,expiresAt};
    });
  }
  function leased(id,change){
    return update(false,(data,now)=>{
      const job=data.jobs.find(j=>j.id===id);
      if(!job||job.worker!==worker||job.leaseUntil<=now)return false;
      change(job,data,now);
      return true;
    });
  }
  function postpone(id,failed){
    return leased(id,(job,data,now)=>{
      job.due=now+(failed?Math.min(2*HOUR,retryMs*2**job.attempts):deferMs);
      if(failed)job.attempts++;
      job.leaseUntil=0;
      delete job.worker;
    });
  }
  function beginDelivery(id){
    // Commit before touching the network. If the receipt is lost, at most one
    // mention wins over sending the same message a second time after restart.
    return leased(id,(job,data,now)=>{
      data.jobs=data.jobs.filter(j=>j.id!==id);
      data.recent.push({id,key:job.key,msg:job.msg,until:now+cooldownMs});
    });
  }
  function finish(id){
    return update(false,({recent})=>{
      const entry=recent.find(r=>r.id===id);
      if(!entry)return false;
      delete entry.id;
      return true;
    });
  }
  function remove(match){
    return update(false,({jobs})=>{
      const index=jobs.findIndex(match);
      if(index<0)return false;
      jobs.splice(index,1);
      return true;
    });
  }
  function resolveQuestion({user,self,question}){
    const key=fingerprint(scope,String(user),normalizeSensitiveText(question),String(self));
    return remove(job=>job.key===key);
  }
  function stats(){
    return update(null,({jobs,recent},now)=>({
      pending:jobs.length,leased:jobs.filter(j=>j.leaseUntil>now).length,
      due:jobs.filter(j=>!j.holdUntil&&j.due<=now&&j.leaseUntil<=now).length,recent:recent.length
    }));
  }
  return {resolveQuestion,enqueue,markReady,claim,beginDelivery,finish,stats,
    retry:id=>postpone(id,true),defer:id=>postpone(id,false),
    cancel:id=>remove(j=>j.id===id),
    cancelMessage:id=>id!=null&&id!==''&&remove(j=>j.msg===messageKey(id))};
}
