import fs from 'node:fs';
import {rejectedCards} from '../../src/v38-card-gate.js';
import {segment} from '../../src/v32-video.js';
import {createReviewer} from '../../src/v3-review.js';
import {loadEvidence} from '../../src/v3-evidence.js';
import assert from 'node:assert/strict';
const read=f=>JSON.parse(fs.readFileSync(f));
const candidate=read('v39/candidate.json');
const cards=Object.values(candidate).concat(Object.values(read('linked35.json')));
const coachCards=Object.fromEntries(Object.entries(candidate).filter(([,x])=>
 ['coach-alternative','coach-summary'].includes(x.kind)));
const rejected=rejectedCards(coachCards);
if(rejected.length){
 // Reserved exit code for attributable card failures only.
 fs.writeFileSync(1,JSON.stringify(rejected));
 process.exit(42);
}
const live=process.argv.includes("--live");
const engine=live&&createReviewer({group:42,proof:loadEvidence('D:/hades-kb/v5'),lookup:()=>null,ledger:{record(){},preference(){return null},feedback(){}},ask:async()=>({related:false})});
// Keep benchmark identities independent of the query parser. A parser
// regression must not make a previously covered question disappear.
const examples=[
 ['盾三慧特分段笔记','神圣乱舞','盾三慧特','coach-summary'],
 ['盾3慧特没拿到怎么替代，分段笔记','冰特','盾三慧特','coach-alternative'],
 ['盾三慧特爹战操作建议','投矛','盾三慧特爹战','coach-summary'],
 ['盾三战特没拿到灭顶之灾分段笔记','混沌乱舞','盾三战特','coach-alternative'],
 ['盾三雷特没有爆裂回旋操作建议','静电','盾三雷特','coach-alternative'],
 ['盾三海特视频笔记','墙','盾三海特','coach-summary'],
 ['矛二冰普视频笔记','三重刺击','矛二冰普','coach-summary'],
 ['矛二爱普操作建议','追矛','矛二爱普','coach-summary'],
 ['盾四酒投视频笔记','血石','盾四酒投','coach-summary'],
 ['盾四海投操作建议','单体','盾四海投','coach-summary'],
 ['炮三狙击操作建议','换弹','炮三狙击','coach-summary'],
 ['剑二慧普操作建议','暴击','剑二慧普','coach-summary'],
 ['剑四爱普操作建议','吸血','剑四爱普','coach-summary'],
 ['哈2战衣四视频分段笔记','第三段','战衣四','coach-summary'],
 ['剑一聚财视频笔记','余额','剑一聚财','coach-summary'],
 ['盾三神圣盾卫分段笔记','受伤','神圣盾卫','fact'],
 ['盾三严冬收割分段笔记','百分之十','严冬收割','fact'],
 ['剑一邀宠召祸分段笔记','受伤','邀宠召祸','fact'],
 ['剑一海底激流分段笔记','求援','海底激流','fact']
];
const strict=live||process.argv.includes('--strict');
const coverage=strict?[]:cards.concat(Object.values(read('verified35.json')));
const missed=[];
let errors=0,id=0,checked=0;
for(const [q,required,topic,kind] of examples){
 const present=coverage.some(x=>kind==='fact'
  ? ['correction','mechanic'].includes(x.kind)&&x.tip.includes(topic)
  : x.topic===topic&&x.kind===kind);
 if(!strict&&!present)continue;
 checked++;
 let a=segment(q,0,cards)?.answer||'';
 if(live){
  const e={group_id:42,user_id:++id+200,self_id:1,message_id:id,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
  a='';await engine.reply({event:e,question:q,send:async text=>{a=text;return {ok:true}}});
 }
 if(!a.includes(required)){missed.push(q);console.log('miss',q,a.slice(0,100));errors++}
}
if(live)engine.close();
console.log('questions',checked,'uncovered',examples.length-checked,'failed',errors);
assert.equal(segment('盾三操作建议',2,cards),null);
assert.equal(segment('黑四分段笔记',1,cards),null);
if(errors){
 console.error('QA_MISSES '+JSON.stringify(missed));
 process.exitCode=1;
}
