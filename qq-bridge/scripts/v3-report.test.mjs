import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {keyOf,DAY,HOUR} from '../src/v3-ledger.js';
import {renderReport} from './v3-report.mjs';

const cli=fileURLToPath(new URL('./v3-report.mjs',import.meta.url));
const group='90'+'1230'+'999';
const now=Date.UTC(2026,4,1,16,30);
const sample=(id,overrides={})=>({
  id,at:now-30*60000,source:'guides',status:'sent',score:92,baseScore:72,
  topic:'哈1 盾3 配装',issues:[],error:'',...overrides
});
const state=turns=>({schema:3,turns,rules:{},cooldown:{},history:[]});
function setup(t){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-review-report-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const folder=path.join(dir,'review-'+keyOf(group));
  fs.mkdirSync(folder);
  const file=path.join(folder,'state.json');
  fs.writeFileSync(path.join(dir,'hades-group.json'),JSON.stringify(group));
  const run=(...args)=>spawnSync(process.execPath,[cli,...args],{cwd:dir,encoding:'utf8'});
  return {dir,folder,file,run};
}

test('delivery, service, safety, knowledge gaps, confidence and improvement are distinct',()=>{
  const report=renderReport(state([
    sample('win',{improved:true}),sample('nochange',{negative:true,confidence:'high'}),
    sample('miss',{source:'fallback',score:8,issues:['no_result']}),
    sample('service',{source:'fallback',score:5,error:'kb_timeout',issues:['no_result']}),
    sample('blocked',{status:'blocked',issues:['unsafe_output']}),
    sample('failed',{status:'failed',improved:true}),
    sample('cancel',{status:'cancelled'}),
    sample('suppress',{status:'suppressed'}),
    sample('week',{negative:true,confidence:'medium',at:now-3*DAY}),
    sample('old',{at:now-7*DAY-1}),sample('future',{at:now+1}),sample('win',{improved:true})
  ]),now);
  for(const row of ['记录总数 | 8 | 9','实际发送 | 4 | 5','服务故障 | 1 | 1','发送失败 | 1 | 1','安全拦截 | 1 | 1','缺少知识 | 1 | 1','取消或抑制 | 2 | 2','高置信纠错 | 1 | 1','改进率 | 50.0%（1/2） | 33.3%（1/3）'])
    assert.ok(report.includes(row),row);
  assert.match(report,/2026-05-02 00:30/);
});

test('group repeated issues separately; count once per turn and give actionable fixes',()=>{
  const report=renderReport(state([
    sample('x',{source:'fallback',issues:['no_result','no_result']}),
    sample('y',{source:'fallback',at:now-DAY}),
    sample('z',{source:'fallback',error:'kb_service'}),
    sample('r',{source:'fallback',error:'kb_service',at:now-7*DAY}),
    sample('negative',{negative:true,confidence:'high',feedbackReason:'incorrect'}),
    sample('ask',{clarify:true,confidence:'high',feedbackReason:'follow_up'})
  ]),now);
  assert.match(report,/哈1 盾3 配装 · 缺少知识，共 2 次/);
  assert.match(report,/哈1 盾3 配装 · 服务故障，共 2 次/);
  assert.match(report,/核对游戏资料/);
  assert.match(report,/检查检索服务/);
  assert.match(report,/高置信纠错 \| 1 \| 1/);
});

test('candidate keywords are allowlisted and exclude fragile cases or private strings',()=>{
  const valid=sample('private-receipt',{topic:'哈2 提丰 怎么打',positive:true,score:90});
  const report=renderReport(state([
    valid,
    ...[{negative:true},{issues:['weak_evidence']},{score:89},{error:'kb_service'},{clarify:true},{source:'fallback'},{status:'failed'}].map((mods,i)=>sample(i+1,{positive:true,...mods})),
    sample('secret',{topic:'昵称SECRET @陌生人 1234567890123',positive:true,
      answer:'明文回答',question:'原始问题',source:'kb',issues:['private_unknown_code']}),
    sample('private',{topic:'**不能打印这段话** 盾3 怎么配',source:'fallback',error:'private_fault'}),
  ]),now);
  const section=report.split('## 候选训练关键词')[1].split('## 策略状态')[0];
  assert.match(section,/哈2 提丰 怎么打/);
  assert.doesNotMatch(section,/盾3/);
  assert.doesNotMatch(report,/私密|SECRET|陌生人|123456|明文回答|原始问题|不能打印|private/);
  assert.ok(!report.includes(valid.id));
});

test('show only independently recognized rules and active cooldowns',()=>{
  const key='1.build.general.weapon';
  const rule={at:now-HOUR,expires:now+DAY,version:3,route:'guides'};
  const data=state([]);
  data.rules={[key]:rule,privateHidden:rule};
  data.cooldown={privateOld:now-1,privateNew:now+1};
  data.history=[{...rule,key,why:'passed_replay',test:{route:'guides',pass:true}}];
  const before=structuredClone(data);
  const report=renderReport(data,now);
  assert.match(report,/1 条有效期内.*1 项冷却中，1 条已过期/);
  assert.match(report,/一代 · 配装 · 一般 · 武器 → 攻略/);
  assert.doesNotMatch(report,/private/);
  assert.deepEqual(data,before);
});

test('CLI discovers hashed group folder without changing the ledger or running rollback controls',t=>{
  const {dir,folder,file,run}=setup(t);
  const original=JSON.stringify(state([sample('SECRET',{positive:true,at:Date.now()-1000})]));
  fs.writeFileSync(file,original);
  fs.writeFileSync(path.join(folder,'rollback.json'),'{}');
  const before=fs.readdirSync(folder);
  for(const input of [dir,folder,file]){
    const r=run('--state',input);
    assert.equal(r.status,0,r.stderr);
    assert.match(r.stdout,/实际发送 \| 1 \| 1/);
    assert.ok(!r.stdout.includes(group)&&!r.stdout.includes('SECRET'));
  }
  assert.equal(fs.readFileSync(file,'utf8'),original);
  assert.deepEqual(fs.readdirSync(folder),before);
});

test('missing snapshots yield an insufficient-data report; no writes without explicit new report path',t=>{
  const {dir,file,run}=setup(t);
  const r=run('--state',dir);
  assert.equal(r.status,0);
  assert.match(r.stdout,/样本不足/);
  assert.doesNotMatch(r.stdout,/NaN|Infinity/);
  assert.equal(fs.existsSync(file),false);
  const out=path.join(dir,'v3-report.md');
  const created=run('--state',dir,'--out',out);
  assert.equal(created.status,0);
  assert.equal(created.stdout,'');
  assert.match(fs.readFileSync(out,'utf8'),/错题巡检/);
  fs.writeFileSync(out,'do not replace');
  for(const output of [out,file,'notes.md','report.txt','hades-group.json']){
    assert.notEqual(run('--state',dir,'--out',output).status,0);
  }
  assert.equal(fs.readFileSync(out,'utf8'),'do not replace');
  assert.equal(fs.existsSync(file),false);
});

test('invalid ledger and invalid options fail without printing potentially private data',t=>{
  const {dir,file,run}=setup(t);
  fs.writeFileSync(file,'broken-sensitive-123456789');
  for(const argv of [['--state',dir],['--state',dir,'--bad','broken-sensitive'],['--state']]){
    const result=run(...argv);
    assert.notEqual(result.status,0);
    assert.equal(result.stdout,'');
    assert.doesNotMatch(result.stderr,/broken-sensitive|123456789|Tencent|Users/);
  }
});
test('report separates model warnings from correction and compares only sufficiently populated periods',()=>{
 const rows=Array.from({length:45},(_,n)=>sample('n'+n,{at:now-(n<23?1:8)*DAY,assessment:n<4?'off_topic':'specific',source:n>=23?'fallback':'guides'}));
 const s=state(rows);
 s.canary={passed:80,cases:80};
 s.recheck={checked:1,withCandidate:1,items:[{topic:'哈2 杖1 杖2 攻略',hits:[{source:'kb'},{source:'private'}]}]};
 const out=renderReport(s,now);
 assert.match(out,/模型提示待检查 \| 4 \| 4/);
 assert.match(out,/高置信纠错 \| 0 \| 0/);
 assert.match(out,/22\/22.*0\/23/);
 assert.match(out,/80\/80/);assert.match(out,/待确认来源 本地知识/);
 assert.doesNotMatch(out,/private/);
});
