import {Worker,isMainThread,parentPort,workerData} from 'node:worker_threads';
import fs from 'node:fs';
import path from 'node:path';
import {openMemory,recall} from './v315-memory.js';

if(!isMainThread&&workerData?.task==='community-v315'){
 const db=openMemory(workerData);
 let changed=false;
 const publish=()=>parentPort.postMessage({rows:db.snapshot()});
 const tick=()=>{try{db.flush();publish();changed=false}catch{parentPort.postMessage({error:true})}};
 parentPort.on('message',event=>{
   try{
    if(event?.command==='flush'){db.flush(true);publish()}
    else if(db.ingest(event))changed=true;
   }catch{parentPort.postMessage({error:true})}
   finally{parentPort.postMessage({ack:true})}
 });
 db.flush(true);publish();
 setInterval(()=>{if(changed)tick()},1000);
 setInterval(tick,60000);
}

export function startCommunity(root,group){
 const file=path.join(root,'community-v315.json');
 if(!fs.existsSync(file))return null;
 const cfg=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
 if(!cfg.enabled||cfg.group!==String(group)||!path.isAbsolute(cfg.raw))return null;
 let rows=[],active=true,count=0,warned=false;
 const warn=()=>{if(!warned)console.warn('community memory unavailable');warned=true};
 const worker=new Worker(new URL('./v315-worker.js',import.meta.url),{
   workerData:{task:'community-v315',root,group,raw:cfg.raw},execArgv:[]});
 worker.on('error',()=>{active=false;rows=[];warn()});
 worker.on('exit',()=>{active=false;rows=[]});
 worker.on('message',m=>{
   if(m.error){rows=[];warn()}
   if(m.ack)count--;
   if(m.rows)rows=m.rows;
 });
 worker.unref();
 return {
  enqueue(event){
   if(!active||count>=256){warn();return false}
   if(!event.message.every(x=>['text','reply','at','face'].includes(x.type)))return true;
   if(event.message.length>32)return true;
   const message=event.message.map(x=>({type:x.type,data:x.type==='text'?{text:String(x.data?.text||'').slice(0,241)}:
      x.type==='at'?{qq:x.data?.qq}:{id:x.data?.id}}));
   const {self_id,user_id,group_id,message_id,post_type,message_type,is_self}=event;
   const {is_bot,role,user_id:owner}=event.sender||{};
   worker.postMessage({self_id,user_id,group_id,message_id,post_type,message_type,is_self,
     sender:{is_bot,role,user_id:owner},message});
   count++;return true;
  },
  recall(q){return active?recall(rows,q):null},
  close(){active=false;return worker.terminate()}
 };
}
