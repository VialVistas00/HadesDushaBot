import {revisit} from './v3-revisit.js';
import {createLedger,HOUR} from './v3-ledger.js';
import assert from 'node:assert/strict';
import test from 'node:test';
import os from 'node:os';
import fs from 'node:fs';
import path from 'node:path';
const now=Date.UTC(2026,11,20);
const turn={at:now-HOUR,id:'t1',status:'sent',source:'fallback',topic:'哈1 盾3 64热 通关截图',score:32,issues:['weak_evidence']};
test('read-only topic review checks only requested evidence and never treats it as a new answer',()=>{
  const actual=[turn,{...turn,id:'t2',user_id:10086,text:'SAMPLE PRIVATE'}, {...turn,status:'failed'},{...turn,at:now-180*HOUR},{...turn,error:'kb_service'}];
  const requests=[];
  const result=revisit(actual,{now,lookup:(route,q)=>{
    requests.push(route);return '群内通关截图 · 匹配 1 局\n哈1 · 盾3 · 64热 · 19:45.00';
  }});
  assert.deepEqual(requests,['runs']);assert.equal(result.checked,1);
  assert.equal(result.items[0].count,2);assert.equal(result.withCandidate,1);
  assert.doesNotMatch(JSON.stringify(result),/PRIVATE|user_id|10086|19:45/);
  assert.equal(actual[0].source,'fallback');
});
test('mismatched and stale results never close a gap',()=>{
  for(const answer of ['群内通关截图 · 哈1 · 弓3 · 64热','群内通关截图 · 哈1 · 盾3 · 32热','群内通关截图 · 旧版本 · 盾3 · 64热',null]){
    assert.equal(revisit([turn],{now,lookup:()=>answer}).withCandidate,0);
  }
});
test('assessment remains advisory, and a fresh failed canary immediately withdraws an active preference',t=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'v3-recheck-'));
 const store=createLedger(root,'42',{clock:()=>now,schedule:false,lookup:()=>null});
 t.after(()=>{store.close();fs.rmSync(root,{recursive:true,force:true})});
 const key='1.build.general.weapon';
 for(let i=1;i<=4;i++)store.record({...turn,key,id:String(i),topic:'哈1 弓'+i+' 配装',source:'guides',at:now-i*HOUR,
   score:92,baseScore:50,issues:[],candidates:[{source:'guides',safe:true,score:92,issues:[]}]});
 store.assess('1','off_topic');store.assess('2','unsafe raw label');
 let r=store.audit({daily:true});
 assert.equal(r.day.modelFlags,1);assert.equal(r.day.assessed,1);
 assert.equal(store.preference(key).route,'guides');
 store.guardPolicies([]);
 assert.equal(store.preference(key),null);
 assert.equal(store.snapshot().changes.at(-1).why,'canary_failed');
});
