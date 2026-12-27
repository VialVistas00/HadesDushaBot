/** Offline: the raw rows pass only through the local process pipe. No HTTP, training,
 * permanent ledger or QQ sends. A time match is an estimate, never a ground truth. */
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer} from '../src/v3-review.js';
import {parseIntent} from '../src/v3-intent.js';
import {evaluate} from '../src/v3-quality.js';
import {loadEvidence,scopeQuestion,constrainAnswer} from '../src/v3-evidence.js';
const [db,group,state,cardDir]=process.argv.slice(2);
if(!cardDir)throw Error('Usage: v3-backtest.mjs DB GROUP STATE V5_DIR');
const child=(args,opts={})=>{
 const r=spawnSync('python',['-B','-X','utf8',...args],{windowsHide:true,encoding:'utf8',maxBuffer:16000000,...opts});
 if(r.status!==0)throw Error('Local snapshot or KB lookup failed. No input was logged.');
 return r.stdout.trim().split(/\r?\n/).filter(Boolean).map(l=>JSON.parse(l));
};
const dataset=child([fileURLToPath(new URL('./v3-history.py',import.meta.url)),db,group]);
const proof=loadEvidence(cardDir);
const questions=[...new Set(dataset.flatMap(({q})=>[scopeQuestion(q).query,scopeQuestion(parseIntent(q).queries.kb).query]).filter(Boolean))];
const records=child(['-c',`import json,sys,dusa_kb as kb
for q in json.load(sys.stdin):
    r=kb.retrieve(q) or {}
    print(json.dumps(r.get("answer","")))`],{input:JSON.stringify(questions),cwd:path.resolve(cardDir)});
const kb=new Map(questions.map((q,i)=>[q,records[i]]));
const {learner,close}=regressionBrain(state);
const old={quote:{},time:{}},byTopic={},byOrigin={},byStatus={},gaps=new Map(),matchCounts={};
let grounded=0,empty=0,serviceOnly=0;
const inc=(obj,k)=>obj[k]=(obj[k]||0)+1;
const reviewer=createReviewer({group:'42',lookup:learner.lookup,proof,
 ledger:{record(){},preference(){return null}},
 ask:async q=>{
   const {query,game}=scopeQuestion(q);
   const a=constrainAnswer(kb.get(query)||'',game);
   return {answer:a,related:!!a,evidence:{chars:a.length,grounded:!!a,retrieval:a?'cards-v5':'unconfirmed'}};
 }});
try{
 for(const [index,{q,a,match}] of dataset.entries()){
   inc(matchCounts,match);
   if(a&&old[match]){
     const grade=evaluate({question:q,answer:a,source:'kb'});
     inc(old[match],grade.verdict);
   }
   const event={self_id:1,user_id:index+10,group_id:42,message_id:index+1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
   const i=parseIntent(q);
   inc(byTopic,i.intent);
   const initial=await learner(event);
   const out=await reviewer.reply({event,question:q,initial,send:async()=>({ok:true})});
   if(!out){serviceOnly++;continue}
   inc(byOrigin,out.source);inc(byStatus,out.status);
   if(out.status==='sent'&&out.source!=='fallback')grounded++;
   else {
     empty++;
     const safe=i.normalized;
     if(safe&&!/\d{4}/.test(safe))gaps.set(safe,(gaps.get(safe)||0)+1);
   }
 }
}finally{close()}
console.log(JSON.stringify({total:dataset.length,matchCounts,old,byTopic,byOrigin,byStatus,grounded,empty,serviceOnly,
 repeatedGaps:[...gaps].filter(([,n])=>n>1).sort((a,b)=>b[1]-a[1]).slice(0,20)},null,2));
