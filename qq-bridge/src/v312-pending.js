import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {createPendingQueue} from './v312-queue.js';
import {createResearch} from './v312-research.js';
import {checked} from './v3-judge.js';
import {evaluate} from './v3-quality.js';
import {videoAnswer} from './v32-video.js';
import {focusedAnswer} from './v313-routing.js';
import {loadChecks} from './v31-editions.js';

const MIN=60000;
export const promised='殿下，这个问题我还没核实，已记入待办。我会查阅游戏脚本和现有资料，稍后进行回复。';
const incomplete='关于刚才没答上的问题，我又核对了本机游戏资料，仍然没有足够依据给出确定答案。能补充一下游戏代数、游戏里的完整名称或具体触发条件吗？';

export function createPending({root,group,queue,library,model,busy=()=>false,enabled=()=>true,
  clock=Date.now,intervalMs=20000,schedule=true,folder,probe=false}){
 group=String(group);
 queue??=createPendingQueue({root,group,clock});
 let onDelivery=null,binding=null,closed=false,working=false,lastSend=0,health=probe?'waiting':'ready',nextProbe=0;
 let lastStatus='',lastReport=0;
 function available(){
  try{return !closed&&!!binding?.ready()&&enabled()&&library.current()}catch{return false}
 }
 const paused=()=>!available()||busy();
 function report(label){
  if(!folder)return;
  try{
   const stats=queue.stats();
   const state={health,bound:!!binding,available:available(),...stats};
   const status=JSON.stringify(state);
   if(status===lastStatus&&clock()-lastReport<5*MIN&&!label)return;
   fs.mkdirSync(folder,{recursive:true,mode:0o700});
   fs.writeFileSync(path.join(folder,'status.json'),JSON.stringify({...state,at:clock(),event:label||'idle'}),{mode:0o600});
   lastStatus=status;lastReport=clock();
  }catch{/* never include questions or exceptions in logs */}
 }
 function prepare(event,question){
  if(!available()||health!=='ready'||String(event.group_id)!==group||!event.self_id||
     !checked(question,300)||event.message?.some(x=>x.type==='at'&&String(x.data?.qq)!==String(event.self_id)))return null;
  return queue.enqueue({self:event.self_id,user:event.user_id,question,
   messageId:event.message_id??event.msg_id,hold:true});
 }
 function settle(ticket,ok){
  if(!ticket||ticket.duplicate)return;
  if(ok)queue.markReady(ticket.id);else queue.cancel(ticket.id);
  report(ok?'queued':'not_delivered');
 }
 async function tick(){
  if(closed||working)return;
  working=true;
  let job,committed=false;
  try{
   report();
   if(paused())return;
   if(health!=='ready'){
    if(clock()<nextProbe)return;
    // This is an internal model/manifest check. It has no event, identity or send path.
    nextProbe=clock()+MIN;
    const hit=await library.research('一代神圣冲刺有什么效果',model,paused);
    health=hit.status==='ready'&&hit.valid()&&hit.answer.includes('反弹')?'ready':'waiting';
    report('model_check');return;
   }
   if(lastSend&&clock()-lastSend<MIN)return;
   job=queue.claim();
   if(!job)return;
   const {id,user,self,question,attempts}=job;
   if(!self||!checked(question,300)){queue.cancel(id);return}
   // New, reviewed routes may cover jobs left pending by an older version.
   // Run them through the same independent judge; never replay chat history.
   const exact=/视频|Mysterra|B站/i.test(question)?videoAnswer(question):focusedAnswer(question);
   let result;
   if(exact?.answer&&exact.evidence.grounded&&checked(exact.answer,650)&&
      evaluate({question,...exact,source:'kb'}).verdict==='good'){
    const label=await model.judge({question,answer:exact.answer});
    if(label==='skipped'){queue.defer(id);return}
    if(label==='specific')result={status:'ready',answer:exact.answer,valid:()=>library.current(),direct:true};
   }
   result??=await library.research(question,model,paused);
   if(paused()||result.status==='defer'){queue.defer(id);return}
   const ok=result.status==='ready';
   // Recheck twice before reporting insufficient evidence. Never fill the
   // gap with an unverified generation, or send another mention after this one.
   if(!ok&&attempts<2){queue.retry(id);report('retry');return}
   const answer=ok?'上次的问题查到了。\n'+result.answer:incomplete;
   const commit=()=>{
    if(committed||paused()||ok&&!result.valid()||!queue.beginDelivery(id))return false;
    committed=true;lastSend=clock();return true;
   };
   const outcome=await binding.send({user,self,answer,commit,onSent:replyIds=>{
    if(committed)onDelivery?.({event:{user_id:user,self_id:self,group_id:group,message:[]},replyIds,kind:'supplement'});
   }});
   if(!committed){
    if(outcome==='cancel')queue.cancel(id);else queue.defer(id);
    return;
   }
   if(outcome==='sent'){
    queue.finish(id);
    if(ok&&!result.direct)library.remember(question,result);
    report(ok?'answered':'insufficient');
   }else report('uncertain');
  }catch{
   if(job&&!committed)queue.defer(job.id);
   report(committed?'delivery_or_cache_error':'unavailable');
  }finally{working=false}
 }
 const timer=schedule?setInterval(tick,intervalMs):null;
 timer?.unref();
 return {group,prepare,settle,tick,stats:queue.stats,
  onDelivery(fn){onDelivery=fn},
  bind(port){if(!binding&&!closed){binding=port;report('bound')}},
  recall(q){return available()&&health==='ready'?library.recall(q):null},
  cancelMessage:id=>queue.cancelMessage(id),
  resolved(event,q){queue.resolveQuestion?.({user:event.user_id,self:event.self_id,question:q})},
  close(){closed=true;clearInterval(timer);binding=null}};
}

// Separate opt-in per deployment. No default sender and no migration from logs.
export function enablePending({root,group,proof,cardDir,model,busy,gateReady}){
 const config=path.join(root,'pending-v312.json');
 function enabled(){
  try{
   const cfg=JSON.parse(fs.readFileSync(config,'utf8').replace(/^\uFEFF/,''));
   return cfg.enabled===true&&cfg.group===String(group);
  }catch{return false}
 }
 if(!enabled()||!proof||!model?.plan||!model?.judge)return null;
 const folder=path.join(root,'pending-'+createHash('sha256').update(JSON.stringify([String(group)])).digest('hex').slice(0,16));
 const baseline=loadChecks(path.join(root,'brain-v2'))?.inputs;
 const library=createResearch({cardDir,baseline,proof,folder});
 return createPending({root,group,model,library,folder,probe:true,enabled:()=>enabled()&&gateReady(),
   busy:()=>busy()||!!model.stats.pending||model.stats.model!=='ready'});
}
