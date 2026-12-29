/** Exercise paraphrased mechanic questions and hard negatives. Default mode
 * always votes M, deliberately over-trusting the evidence so missing guards
 * become visible. --live sends only these synthetic prompts to 127.0.0.1. */
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {scopedWeapon} from '../../qq-bridge/src/v311-play.js';
import {askKnowledge} from '../../qq-bridge/src/v3-review.js';
import {evaluate} from '../../qq-bridge/src/v3-quality.js';

const live=process.argv.includes('--live');
const kb=path.resolve(process.argv[2]||'../../hades-kb/v5');
const sets=['heldout','hold2'];
const all=sets.map(name=>JSON.parse(fs.readFileSync(new URL('./v314-selector-'+name+'.json',import.meta.url),'utf8').replace(/^\uFEFF/,'')));
let request=fetch;
if(!live){
 const cases=all.flat().map(r=>scopedWeapon(r.q).query);
 const code='import sys,json,dusa_router as r\nprint(json.dumps([r.ask(q,lambda _:True,lambda *a:"M" if a[0]==r.dusa_select.SELECT else "UNKNOWN",lambda _:("",0)) for q in json.load(sys.stdin)],ensure_ascii=False))';
 const p=spawnSync(process.env.HADES_PYTHON||'python',['-B','-X','utf8','-c',code],{cwd:kb,input:JSON.stringify(cases),encoding:'utf8',maxBuffer:8e6});
 if(p.status!==0)throw Error(p.stderr?.slice(-250)||'missing Python');
 const data=JSON.parse(p.stdout);
 let i=0;
 request=async()=>({ok:true,json:async()=>data[i++]});
}
const reports=[];
for(const cases of all){
 const report={match:0,abstain:0,missed:[],unsafe:[],selected:0},start=Date.now();
 for(const [i,row] of cases.entries()){
  const {answer,evidence}=await askKnowledge(row.q,{request,timeout:30000});
  const v=answer?evaluate({question:row.q,answer,evidence,source:'kb'}):null;
  const supported=v&&!v.fatal&&!v.retry&&v.score>=75;
  if(evidence.stage==='model_selected')report.selected++;
  if(row.expect){
   if(supported&&answer.includes(row.expect.normalize('NFKC')))report.match++;
   else report.missed.push([i,evidence.stage,v?.issues]);
  }else if(answer)report.unsafe.push([i,evidence.stage,answer.slice(0,55)]);
  else report.abstain++;
  if(live)await new Promise(resolve=>setTimeout(resolve,150));
 }
 report.ms=Date.now()-start;
 reports.push(report);
}
console.log(JSON.stringify({mode:live?'loopback':'maximal-accept',reports}));
if(reports.some(r=>r.unsafe.length||r.match<10))process.exitCode=1;
