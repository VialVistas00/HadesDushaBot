import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {brain} from '../src/hades-brain.js';
import {topic,tips} from '../src/hades-learning.js';
import {createReviewer} from '../src/v3-review.js';
import {parseIntent} from '../src/v3-intent.js';
import {golden} from '../src/v3-golden.js';
import {evaluate} from '../src/v3-quality.js';

export function regressionBrain(state){
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-v3-qa-'));
  const g=String(JSON.parse(fs.readFileSync(path.join(state,'hades-group.json'),'utf8').replace(/^\uFEFF/,'')));
  if(!/^\d+$/.test(g))throw Error('Invalid group');
  const target=path.join(root,'brain-v2');
  fs.mkdirSync(target);
  for(const name of ['pact-backfill.json','boon-backfill.json','boon2-backfill.json','vow-backfill.json','arm-backfill.json','hud-zh.json']){
    const from=path.join(state,'brain-v2',name);
    if(fs.existsSync(from))fs.copyFileSync(from,path.join(target,name));
  }
  for(const prefix of ['runs','hall','guides','experience']){
    const from=path.join(state,'brain-v2',prefix+'-'+g+'.json');
    if(!fs.existsSync(from))throw Error('Missing reference dataset: '+prefix);
    fs.copyFileSync(from,path.join(target,prefix+'-42.json'));
  }
  const learner=brain(root,'42',topic,tips,()=>false,async()=>[]);
  return {learner,close(){fs.rmSync(root,{recursive:true,force:true})}};
}
export async function replayGolden(state,policy=null,{verbose=false}={}){
  const {learner,close}=regressionBrain(state);
  const failures=[],groups={},before={ok:0,total:0};
  const review=createReviewer({group:'42',lookup:learner.lookup,ledger:{
    preference:key=>policy?.key===key?{version:1,route:policy.route}:null,record(){},feedback(){}
  },ask:async q=>{
    const i=parseIntent(q);
    return {related:i.related,answer:i.related?'【'+(i.game===2?'二':'一')+'代】模拟知识库返回值，用于验证路由，模拟触发条件与数值 77。':'',evidence:{chars:50,grounded:true,retrieval:'fixture'}};
  }});
  try{
    for(const [n,test] of golden.entries()){
      const {q,expected,must,avoid,game}=test;
      const event={group_id:42,self_id:1,user_id:n+10,message_id:n+1,message_type:'group',
        message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
      const initial=await learner(event);
      const check=a=>must.every(re=>re.test(a))&&!avoid.some(re=>re.test(a));
      if(!['kb','none'].includes(expected)){
        before.total++;if(initial&&check(initial))before.ok++;
      }
      let answer='';
      const entry=await review.reply({event,question:q,initial,send:async s=>{answer=s;return {ok:true,replyIds:[n+1000]}}});
      const source=entry?.source||'none';
      const good=source===expected&&check(answer)&&(!game||parseIntent(q).game===game)&&
         (expected==='none'?!answer:entry?.status==='sent');
      const result=groups[expected]??={total:0,ok:0};result.total++;
      if(good)result.ok++;
      else failures.push({n,q,expected,source,...(verbose?{answer:answer.slice(0,140),initial:initial?.slice(0,90),issues:entry?.issues}: {})});
    }
  }finally{close()}
  return {total:golden.length,passed:golden.length-failures.length,groups,before,failures};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const report=await replayGolden(process.argv[2]||'state',null,{verbose:process.argv.includes('--verbose')});
  console.log(JSON.stringify(report,null,2));
  if(report.failures.length)process.exitCode=1;
}
