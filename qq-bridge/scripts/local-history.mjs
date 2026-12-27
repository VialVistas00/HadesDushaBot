import fs from 'node:fs';
import path from 'node:path';
import {setTimeout as sleep} from 'node:timers/promises';
import {randomBytes,createHmac} from 'node:crypto';
import {extractHistory} from '../src/hades-history.js';
const [dir,account,group,limit='1000',wait='0']=process.argv.slice(2);
if(!dir||!/^\d+$/.test(account)||!/^\d+$/.test(group)||!(Number(limit)>0))throw Error('Invalid arguments');
const token=fs.readFileSync(path.join(dir,'data','config','local-token'),'utf8').trim();
const call=async (action,params={})=>{
  const res=await fetch('http://127.0.0.1:3000/'+action,{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify(params),signal:AbortSignal.timeout(20000)});
  if(!res.ok)throw Error('HTTP '+res.status);
  const j=await res.json();
  if(j.retcode!==0)throw Error('OneBot code '+j.retcode);
  return j.data;
};
async function check(){
  if(String((await call('get_login_info')).user_id)!==account||!(await call('get_status')).online)throw Error('Wrong account or offline');
}
const dest=new URL('../state/history-local/',import.meta.url);
fs.mkdirSync(dest,{recursive:true});
const salt=randomBytes(32),seen=new Set(),rows=[];
let cursor,oldest=Infinity,newest=0,pages=0,previous,reason='limit',miss=0;
const until=Date.now()+Number(wait)*1000;
const local=t=>new Date(t*1000+28800000).toISOString().slice(0,16).replace('T',' ');
function save(){
  const result=extractHistory(rows);
  const info={pages,distinct:seen.size,text:rows.length,oldest:oldest<Infinity?local(oldest):null,newest:newest?local(newest):null,mentions:result.mentions,builds:result.edges.length,reason};
  console.log(JSON.stringify(info));
  fs.writeFileSync(new URL('onebot-progress.json',dest),JSON.stringify(info));
  if(seen.size) {
    fs.writeFileSync(new URL('onebot-summary.tmp',dest),JSON.stringify(result));
    fs.renameSync(new URL('onebot-summary.tmp',dest),new URL('onebot-summary.json',dest));
  }
}
try {
while(seen.size<Number(limit)){
  await check();
  const params={group_id:Number(group),count:100};
  if(cursor!==undefined)params.message_id=cursor;
  const {messages:m}=await call('get_group_msg_history',params);
  if(!Array.isArray(m))throw Error('Invalid history response');
  if(!m.length){
    if(!pages&&Date.now()<until){await sleep(7000);continue}
    if(pages&&miss++<2){await sleep(3000);continue}
    reason=pages?'empty-page':'no-anchor';break;
  }
  miss=0;
  if(m.some(x=>String(x.group_id)!==group||!Number.isSafeInteger(x.message_id)||!Number.isFinite(x.time)))throw Error('Unexpected group or message shape');
  const before=seen.size;
  if(m[0].time>m.at(-1).time)m.reverse();
  for(const x of m){
    if(seen.has(x.message_id))continue;
    seen.add(x.message_id);oldest=Math.min(oldest,x.time);newest=Math.max(newest,x.time);
    if(!x.user_id||x.sender?.nickname==='杜莎'||x.sender?.card==='杜莎'||!Array.isArray(x.message))continue;
    const s=x.message.filter(p=>p.type==='text').map(p=>p.data.text).join(' ').trim();
    if(!s||/https?:|\d{6}|【实战建议】|殿下/.test(s))continue;
    const [date,time]=local(x.time).split(' ');
    rows.push([date.replaceAll('-','/'),time,createHmac('sha256',salt).update(String(x.user_id)).digest('hex').slice(0,24),s]);
  }
  pages++;
  if(seen.size===before||cursor===m[0].message_id){reason='repeat';break}
  if(previous&&Math.max(...m.map(x=>x.time))>previous+60){reason='out-of-order';break}
  cursor=m[0].message_id;previous=oldest;
  if(pages===1||pages%25===0)save();
  if(seen.size<Number(limit))await sleep(900);
}
await check();
} catch(e){reason='error';console.error(e.message);process.exitCode=1}
finally{save()}
