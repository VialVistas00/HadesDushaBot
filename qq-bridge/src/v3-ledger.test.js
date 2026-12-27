import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createLedger,policyKey,replay,HOUR,DAY} from './v3-ledger.js';

// Deliberately synthetic: no production state, network, QQ clients or real clock.
const NOW=Date.UTC(2026,4,5,15,59);
const MIN=60_000;
const KEY='1.build.general.weapon';
const other='2.strategy.level.weapon';
const GROUP='synthetic-group-a';
function fixture(t,options={}) {
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-ledger-'));
  const active=[];
  let now=NOW;
  const open=(group=GROUP,overrides={})=>{
    const instance=createLedger(root,group,{clock:()=>now,schedule:false,...options,...overrides});
    active.push(instance);
    return instance;
  };
  t.after(()=>{
    for(const store of active)store.close();
    fs.rmSync(root,{recursive:true,force:true});
  });
  const store=open();
  return {store,open,set:value=>{now=value;},folder:store.folder,
    state:path.join(store.folder,'state.json'),report:path.join(store.folder,'report.json')};
}
function turn(n,overrides={}) {
  const source=overrides.source??'guides';
  const score=overrides.score??92;
  return {id:'event-'+n,at:NOW-(n+1)*HOUR,key:KEY,topic:'哈1 盾'+(n%4+1)+' 配装',
    version:0,source,score,baseScore:82,issues:[],error:'',improved:true,status:'sent',
    candidates:[{source,safe:true,score,issues:[]}],...overrides};
}
const cases=(extra={})=>[0,1,2].map(i=>turn(i,extra));
function publish(store,extra={}) {
  for(const c of cases(extra))store.record({...c,id:c.id+'-'+c.key});
  return store.audit({daily:true});
}
test('intent keys separate games, difficulty zero, and specialist requests',()=>{
  const base={game:1,intent:'build',weapon:'盾3',normalized:'盾3 配装',level:null};
  assert.equal(policyKey(base),KEY);
  assert.equal(policyKey({...base,level:0}),'1.build.level.weapon');
  assert.notEqual(policyKey({...base,game:2}),KEY);
  for(const [label,bucket] of [['镜子','mirror'],['锤子','hammer'],['面板','panel'],['誓约','pact']])
    assert.equal(policyKey({...base,normalized:label}), '1.build.general.'+bucket);
});

test('replay requires 3 distinct topics, 2 different hour buckets and at least 10 points gain',()=>{
  const sample=cases();
  const passed=replay(sample,'guides');
  assert.equal(passed.pass,true);
  assert.equal(passed.wins,3);
  assert.equal(passed.improvement,30);
  assert.equal(passed.losses,0);
  assert.equal(replay(sample.slice(0,2),'guides').pass,false);
  assert.equal(replay(cases({at:NOW-HOUR}),'guides').pass,false);
  assert.equal(replay(cases({baseScore:83}),'guides').pass,false);
  assert.equal(replay([...sample,...sample],'guides').wins,3);
  assert.equal(replay(cases({topic:'哈1 弓2'}),'guides').wins,1);
});

test('unsafe, undelivered, fallback and service-error samples cannot justify promotion',()=>{
  const eligible=cases().slice(0,2);
  for(const bad of [{status:'failed'},{status:'cancelled'},{status:'pending'},{status:'blocked'},
    {source:'fallback'},{source:'kb'},{error:'kb_service'},{negative:true},
    {candidates:[{source:'guides',safe:false,score:100}]}]){
    const r=replay([...eligible,turn(2,bad)],'guides');
    assert.equal(r.pass,false,JSON.stringify(bad));
  }
  for(const extra of [{score:81},{negative:true}]){
    const r=replay([...cases(),turn(3,extra)],'guides');
    assert.equal(r.losses,1);
    assert.equal(r.pass,false);
  }
});

test('release waits for ten-minute feedback window; seven-day horizon and canPromote veto',t=>{
  const {store,set,open}=fixture(t);
  const recent=cases();
  recent[2].at=NOW-10*MIN+1;
  recent.forEach(store.record);
  store.audit({daily:true});
  assert.equal(store.preference(KEY),null);
  set(NOW+1);
  store.audit({daily:true});
  assert.equal(store.preference(KEY)?.route,'guides');
  const stale=open('stale');
  stale.record(turn(0,{at:NOW-7*DAY}));
  stale.record(turn(1));stale.record(turn(2));
  assert.equal(stale.audit({daily:true}).version,0);
  assert.equal(publish(open('blocked',{canPromote:()=>false})).version,0);
  assert.equal(publish(open('mechanics'),{key:'1.mechanic.general.topic'}).version,0);
  assert.equal(publish(open('unknown-route'),{source:'untrusted-route'}).version,0);
});

test('automatic daily promotion uses Shanghai midnight, persists and remains group-scoped',t=>{
  const {store,set,open,folder,report}=fixture(t);
  store.audit();
  cases().forEach(store.record);
  assert.equal(store.audit().version,0);
  set(NOW+MIN);
  const after=store.audit();
  assert.equal(after.version,1);
  assert.equal(after.changes.at(-1).why,'passed_replay');
  assert.equal(store.audit().version,1);
  assert.equal(JSON.parse(fs.readFileSync(report,'utf8')).version,1);
  const saved=store.preference(KEY);
  saved.route='experience';
  assert.equal(store.preference(KEY).route,'guides');
  store.close();
  assert.equal(open().preference(KEY).route,'guides');
  const separate=open('synthetic-group-b');
  assert.notEqual(separate.folder,folder);
  assert.equal(separate.preference(KEY),null);
  assert.equal(separate.snapshot().week.total,0);
});

test('negative feedback counts once per turn and rollback considers only delivered current-version turns',t=>{
  const {store}=fixture(t);
  const first=publish(store);
  const record=(n,more={})=>store.record(turn(n,{at:NOW,version:first.version,...more}));
  record(4,{score:74,version:0});record(5,{score:74,status:'failed'});
  record(6,{score:74,source:'runs'});record(7,{score:75});record(8);
  for(let i=0;i<3;i++)store.feedback({id:'event-8',kind:'negative',confidence:'high'});
  store.feedback({id:'event-5',kind:'negative'});
  store.feedback({id:'unknown',kind:'negative'});
  store.feedback({id:'event-7',kind:'bogus'});
  assert.equal(store.snapshot().day.negative,1);
  assert.equal(store.preference(KEY).route,'guides');
  record(9,{score:74});
  assert.equal(store.preference(KEY),null);
  assert.equal(store.snapshot().changes.at(-1).why,'regression');
});

test('regression considers only the most recent 12 turns of that rule',t=>{
  const {store}=fixture(t);
  const {version}=publish(store);
  for(let i=0;i<14;i++)store.record(turn(i+100,{at:NOW,version,score:i===0||i===13?74:90}));
  assert.ok(store.preference(KEY));
  store.record(turn(115,{at:NOW,version,score:60}));
  assert.equal(store.preference(KEY),null);
});

test('manual rollback persists, is idempotent and enforces seven full days of cooldown',t=>{
  const {store,set,open}=fixture(t);
  publish(store);
  assert.equal(store.rollback(KEY),true);
  assert.equal(store.rollback(KEY),false);
  store.close();
  const next=open();
  assert.equal(next.snapshot().cooldown[KEY],NOW+7*DAY);
  assert.equal(next.snapshot().version,2);
  set(NOW+7*DAY-1);
  for(const n of [0,1,2])next.record(turn(n+100,{at:NOW+6*DAY+n*HOUR,source:'experience'}));
  next.audit({daily:true});
  assert.equal(next.preference(KEY),null);
  set(NOW+7*DAY);
  next.audit({daily:true});
  assert.equal(next.preference(KEY).route,'experience');
  assert.equal(next.snapshot().version,3);
});

test('rule expiry is effective at day 14 and stale samples leave state at day 30',t=>{
  const {store,set,state}=fixture(t);
  publish(store);
  set(NOW+14*DAY-1);assert.ok(store.preference(KEY));
  set(NOW+14*DAY);assert.equal(store.preference(KEY),null);
  assert.equal(store.snapshot().changes.at(-1).why,'expired');
  set(NOW+30*DAY);store.audit();
  assert.equal(JSON.parse(fs.readFileSync(state,'utf8')).turns.length,0);
});

test('candidate and summary exports omit IDs, duplicate issues, uncertain and unconfirmed training samples',t=>{
  const {store,folder,report}=fixture(t);
  const noisy=turn(0,{id:'private-receipt-sentinel',score:90,at:NOW-20*MIN});
  store.record(noisy);
  for(const kind of ['positive','positive'])store.feedback({id:noisy.id,kind});
  store.record(turn(1,{positive:true,score:89}));
  store.record(turn(2,{positive:true,negative:true}));
  store.record(turn(3,{positive:true,issues:['evasive','evasive']}));
  store.record(turn(4,{positive:true,status:'failed',score:1}));
  store.record(turn(5,{at:NOW-2*DAY}));
  const r=store.audit();
  assert.equal(r.hour.total,1);
  assert.equal(r.day.total,5);
  assert.equal(r.week.total,6);
  assert.equal(r.day.meanScore,91);
  assert.equal(r.day.problems.find(x=>x.issue==='evasive').count,1);
  assert.equal(r.day.problems.find(x=>x.issue==='send_failed').count,1);
  assert.deepEqual(r.candidates,[{topic:noisy.topic,source:noisy.source,score:90}]);
  assert.equal(path.basename(folder).includes(GROUP),false);
  const serialized=fs.readFileSync(report,'utf8');
  assert.equal(serialized.includes(noisy.id),false);
  assert.equal(serialized.includes(GROUP),false);
});

test('unknown route in tampered state is never used; invalid state schema is rejected',t=>{
  const {store,state,open}=fixture(t);
  publish(store);store.close();
  const data=JSON.parse(fs.readFileSync(state,'utf8'));
  data.rules[KEY].route='untrusted-route';
  fs.writeFileSync(state,JSON.stringify(data));
  assert.equal(open().preference(KEY),null);
  fs.writeFileSync(state,JSON.stringify({...data,schema:999}));
  assert.throws(()=>open());
});

test('startup rollback accepts only matching version and scopes a wildcard to its group',t=>{
  const {store,folder,open}=fixture(t);
  publish(store);
  publish(store,{key:other,source:'experience'});
  const version=store.snapshot().version;store.close();
  const command=path.join(folder,'rollback.json');
  fs.writeFileSync(command,JSON.stringify({key:'*',version:version-1}));
  const stale=open(GROUP,{schedule:true});
  assert.equal(stale.snapshot().version,version);
  stale.close();
  fs.writeFileSync(command,JSON.stringify({key:'*',version}));
  const applied=open(GROUP,{schedule:true});
  assert.equal(applied.preference(KEY),null);
  assert.equal(applied.preference(other),null);
  assert.equal(applied.snapshot().version,version+2);
  applied.close();
});

test('ingest strips private fields, clones nested candidates and deduplicates turn IDs',t=>{
  const {store,state}=fixture(t);
  const marker='DO-NOT-STORE-SYNTHETIC-BODY';
  const entry=turn(1,{question:marker,answer:marker,sender:{nickname:marker},message_id:marker});
  entry.candidates[0].answer=marker;
  store.record(entry);
  entry.candidates[0].score=0;
  store.record({...entry,status:'failed'});
  store.flush();
  const raw=fs.readFileSync(state,'utf8');
  assert.equal(raw.includes(marker),false);
  const {turns}=JSON.parse(raw);
  assert.equal(turns.length,1);
  assert.equal(turns[0].status,'sent');
  assert.equal(turns[0].candidates[0].score,92);
});

test('snapshot mutation and swapping an approved route on disk cannot publish another preference',t=>{
  const {store,state,open}=fixture(t);
  const report=publish(store);
  report.rules[KEY].route='experience';
  report.changes.at(-1).test.pass=false;
  assert.equal(store.preference(KEY).route,'guides');
  store.close();
  const veto=open(GROUP,{canPromote:()=>false});
  assert.equal(veto.preference(KEY),null);
  veto.close();
  const tampered=JSON.parse(fs.readFileSync(state,'utf8'));
  tampered.rules[KEY].route='experience';
  fs.writeFileSync(state,JSON.stringify(tampered));
  assert.equal(open().preference(KEY),null);
});

test('malformed rollback requests do not prevent the initial scheduled audit',t=>{
  const {store,folder,open,report}=fixture(t);
  store.close();
  fs.writeFileSync(path.join(folder,'rollback.json'),'{invalid');
  const warnings=[];
  const reopened=open(GROUP,{schedule:true,warn:msg=>warnings.push(msg)});
  assert.ok(warnings.includes('review_bad_control'));
  assert.equal(JSON.parse(fs.readFileSync(report,'utf8')).generated,NOW);
  assert.equal(reopened.rollback('__proto__'),false);
  reopened.close();
});
test('explicit negative feedback outweighs an advisory abstention or off-topic verdict',()=>{
 for(const assessment of ['off_topic','generic','abstain']){
  const r=replay([...cases(),turn(9,{negative:true,assessment})],'guides');
  assert.equal(r.losses,1);assert.equal(r.pass,false);
 }
});
test('medium feedback alone cannot revoke a live rule; explicit quoted feedback can',t=>{
 const {store}=fixture(t);
 const {version}=publish(store);
 for(const i of [7,8]){
   store.record(turn(i,{at:NOW,version}));
   store.feedback({id:'event-'+i,kind:'negative',confidence:'medium',reason:'incorrect'});
 }
 assert.ok(store.preference(KEY));
 for(const i of [7,8]){
   store.feedback({id:'event-'+i,kind:'negative',confidence:'high',reason:'off_topic'});
   store.feedback({id:'event-'+i,kind:'negative',confidence:'medium',reason:'incorrect'});
 }
 assert.equal(store.preference(KEY),null);
});
