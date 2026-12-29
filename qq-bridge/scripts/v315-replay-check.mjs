// Isolated integration harness: no QQ connection or model server.
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
import assert from 'node:assert/strict';
import {brain} from '../src/hades-brain.js';
import {topic,tips} from '../src/hades-learning.js';
import {screenPolicies} from '../src/v3-gate.js';
import {loadEvidence} from '../src/v3-evidence.js';
import {createReviewer} from '../src/v3-review.js';
import {openMemory} from '../src/v315-memory.js';

const [state,kb,source]=process.argv.slice(2).map(s=>path.resolve(s));
const raw=path.resolve(kb,'../raw');
const group=String(JSON.parse(fs.readFileSync(path.join(state,'hades-group.json'),'utf8')));
assert.match(group,/^\d+$/);
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'dusa315-readback-'));
let l,r;
try{
 const root=path.join(temp,'brain-v2');
 fs.mkdirSync(root);
 for(const f of fs.readdirSync(path.join(state,'brain-v2'))){
  if(!/^(?:runs-|guides-|hall-|experience-|.*-backfill\.json|hud-zh\.json)/.test(f))continue;
  if(!f.endsWith('.json'))continue;
  fs.copyFileSync(path.join(state,'brain-v2',f),path.join(root,f));
 }
 fs.copyFileSync(path.join(source,'memory-v315.json'),path.join(root,'memory-v315.json'));
 fs.writeFileSync(path.join(root,'community-v315.json'),JSON.stringify({enabled:true,group,raw}));
 const db=openMemory({root,group,raw}),rows=db.snapshot();
 assert.ok(rows.length>0);
 assert.equal(db.stats().files,db.stats().total);
 l=brain(temp,group,topic,tips,()=>false,async()=>[]);
 const proof=loadEvidence(kb);
 for(let attempt=0;attempt<120&&!l.community?.recall('群友最近'+rows[0].id+'怎么玩');attempt++)
  await new Promise(ok=>setTimeout(ok,100));
 const gate=await screenPolicies({preview:l.preview,lookup:l.lookup,proof});
 console.log('canary',gate.passed,gate.cases,gate.failures);
 assert.equal(gate.passed,gate.cases);
 r=createReviewer({group:42,proof,lookup:l.lookup,ledger:{record(){},feedback(){},preference(){}},
  schedule:false,ask:async()=>({related:false})});
 let seq=0;
 for(const id of new Set(rows.map(v=>v.id))){
  const question='群友最近'+id+'怎么玩';
  const event={group_id:42,self_id:1,user_id:100+(++seq),message_id:seq,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let ans='';
  const entry=await r.reply({event,question,initial:await l.preview(question),send:async s=>{ans=s;return {ok:true}}});
  assert.equal(entry?.source,'live',id);
  assert.ok(ans.includes(id)&&ans.includes('本机脚本')&&ans.includes('玩家经验'));
 }
 console.log('live retrieval',seq,'records',rows.length,'checksums',db.stats().files);
}finally{
 r?.close();await l?.community?.close();fs.rmSync(temp,{recursive:true,force:true});
}
