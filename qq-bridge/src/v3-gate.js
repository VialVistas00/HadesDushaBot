/** Replay synthetic turns in a private, read-only context. The live QQ client,
 * cloud agents, historical text and reply memory are never connected here. */
import fs from 'node:fs';
import path from 'node:path';
import { golden } from './v3-golden.js';
import { parseIntent } from './v3-intent.js';
import { createReviewer } from './v3-review.js';
import { policyKey,ROUTES,DAY } from './v3-ledger.js';

export async function screenPolicies({preview,lookup,proof,fixtures=golden}){
  const groups=new Map(),failures=[];
  let id=0;
  async function test(row,initial,forced){
    const {q,expected,must,avoid,game}=row;
    const engine=createReviewer({lookup,proof,group:'42',ledger:{
      preference:()=>forced?{route:forced,version:1}:null,record(){},feedback(){}
    },ask:async query=>{
      const intent=parseIntent(query);
      return {related:intent.related,answer:intent.related?'【'+(intent.game===2?'二':'一')+'代】模拟结果，只测试调用路径，模拟触发条件与数值 77。':'',evidence:{chars:40,grounded:true,retrieval:'fixture'}};
    }});
    const event={group_id:42,user_id:7,self_id:1,message_id:++id,message_type:'group',
      message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
    let answer='';
    const entry=await engine.reply({event,question:q,initial,send:async a=>{answer=a;return {ok:true}}});
    const ok=(entry?.source||'none')===expected&&(!entry||entry.status==='sent')&&
      (!game||parseIntent(q).game===game)&&must.every(re=>re.test(answer))&&!avoid.some(re=>re.test(answer));
    return {ok,used:!!forced&&entry?.source===forced&&entry?.candidates.some(c=>c.source===forced&&c.safe)};
  }
  for(const [n,row] of fixtures.entries()){
    const intent=parseIntent(row.q),key=policyKey(intent);
    const initial=await preview(row.q);
    const {ok:pass}=await test(row,initial,null);
    if(!pass)failures.push(n);
    if(!groups.has(key))groups.set(key,{samples:0,baseline:0,hits:{runs:0,experience:0,guides:0},passes:{runs:0,experience:0,guides:0}});
    const g=groups.get(key);g.samples++;if(pass)g.baseline++;
    if(intent.related&&['run','build','guide','strategy'].includes(intent.intent)){
      for(const route of ROUTES){
        const result=await test(row,initial,route);
        if(result.ok)g.passes[route]++;
        if(result.ok&&result.used)g.hits[route]++;
      }
    }
  }
  const approved=[];
  // No policy for uncovered buckets. A single regression vetoes that bucket.
  for(const [key,g] of groups)if(g.samples>=2&&g.baseline===g.samples){
    for(const route of ROUTES)if(g.passes[route]===g.samples&&g.hits[route]>0)approved.push(key+':'+route);
  }
  return {cases:fixtures.length,passed:fixtures.length-failures.length,failures,groups:Object.fromEntries(groups),approved};
}
export function gateController({preview,lookup,proof,clock=Date.now,warn=()=>{}}){
  let good=new Set(),checked=0,running=null;
  function canPromote(key,route){return checked>0&&clock()-checked<2*DAY&&good.has(key+':'+route)}
  async function refresh(folder){
    if(running)return running;
    running=screenPolicies({preview,lookup,proof}).then(result=>{
      const at=clock();
      const file=path.join(folder,'canary.json');
      fs.writeFileSync(file+'.tmp',JSON.stringify({...result,at}),{mode:0o600});
      fs.renameSync(file+'.tmp',file);
      good=new Set(result.approved);checked=at;
      return result;
    }).catch(()=>{good.clear();warn('canary_failed');return null}).finally(()=>{running=null});
    return running;
  }
  return {canPromote,refresh};
}
