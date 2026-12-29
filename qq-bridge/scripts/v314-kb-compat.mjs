// The KB's own questions should survive Node framing, not just pass direct
// Python lookup. No generated answers, QQ, training updates or model traffic.
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {scopedWeapon} from '../src/v311-play.js';
import {askKnowledge} from '../src/v3-review.js';
const dir=path.resolve(process.argv[2]||'../hades-kb/v5');
const items=['train_v5','validation_v5'].flatMap(file=>fs.readFileSync(path.join(dir,file+'.jsonl'),'utf8').trim().split(/\r?\n/).map(s=>JSON.parse(s)));
const py='import json,sys,dusa_router as router\nprint(json.dumps([router.ask(s,lambda _:True,lambda *a:"UNKNOWN",lambda _:("",0)) for s in json.load(sys.stdin)],ensure_ascii=False))';
const framed=items.map(r=>scopedWeapon(r.question).query);
const p=spawnSync(process.env.HADES_PYTHON||'python',['-B','-X','utf8','-c',py],{input:JSON.stringify(framed),encoding:'utf8',maxBuffer:20e6,cwd:dir});
if(p.status!==0)throw Error(p.stderr?.slice(-500)||'Python failed');
const data=JSON.parse(p.stdout);
let failures=[],classes={},missing=0;
for(const [i,row] of items.entries()){
 const z=data[i],q=row.question;
 const r=await askKnowledge(q,{request:async()=>({ok:true,json:async()=>z})});
 const noAnswer=row.kind==='insufficient';
 if(noAnswer)missing++;
 let error;
 if(noAnswer){if(r.answer)error='unexpected_answer'}
 else if(!r.answer)error=r.evidence.stage;
 else if(!r.answer.startsWith(row.game==='hades1'?'【一代】':'【二代】'))error='wrong_edition';
 else if(z.retrieval==='reviewed-query'&&z.intent==='aspect'&&['effect','identity'].includes(row.kind)){
  // The reviewed form description may give a tip in addition to the fact.
  const want=scopedWeapon(q).id;
  if(!want||!r.answer.includes(want)||!r.answer.includes(scopedWeapon(q).row.name))error='wrong_form';
 }else if(!z.sources?.some(ref=>row.sources.includes(ref)))error='source_changed';
 if(error){
   failures.push({q,s:framed[i],kind:row.kind,error,mode:z.retrieval,slot:z.binding?.slots,form:z.binding?.weapons});
   classes[error]=(classes[error]||0)+1;
 }
}
console.log(JSON.stringify({n:items.length,insufficient:missing,failed:failures.length,classes,examples:failures.slice(0,process.argv.includes('--all')?items.length:10)}));
if(failures.length)process.exitCode=1;
