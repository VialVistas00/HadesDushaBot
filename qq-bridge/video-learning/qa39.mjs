import fs from 'node:fs';
import {segment,videoAnswer} from '../../src/v32-video.js';
import {createReviewer} from '../../src/v3-review.js';
import {loadEvidence} from '../../src/v3-evidence.js';
import assert from 'node:assert/strict';
const read=f=>JSON.parse(fs.readFileSync(f));
const cards=Object.values(read('v39/candidate.json')).concat(Object.values(read('linked35.json')));
const engine=createReviewer({group:42,proof:loadEvidence('D:/hades-kb/v5'),lookup:()=>null,ledger:{record(){},preference(){return null},feedback(){}},ask:async()=>({related:false})});
const examples=[
 ['盾三慧特分段笔记','神圣乱舞'],['盾3慧特没拿到怎么替代，分段笔记','冰特'],['盾三慧特爹战操作建议','投矛'],['盾三战特没拿到灭顶之灾分段笔记','混沌乱舞'],['盾三雷特没有爆裂回旋操作建议','静电'],['盾三海特视频笔记','墙'],['矛二冰普视频笔记','三重刺击'],['矛二爱普操作建议','追矛'],['盾四酒投视频笔记','血石'],['盾四海投操作建议','单体'],['炮三狙击操作建议','换弹'],['剑二慧普操作建议','暴击'],['剑四爱普操作建议','吸血'],['哈2战衣四视频分段笔记','第三段'],['剑一聚财视频笔记','余额'],['盾三神圣盾卫分段笔记','受伤'],['盾三严冬收割分段笔记','百分之十'],['剑一邀宠召祸分段笔记','受伤'],['剑一海底激流分段笔记','求援']];
let errors=0,id=0;
for(const [q,required] of examples){
 let a=segment(q,0,cards)?.answer||'';
 if(process.argv.includes('--live')){
  const e={group_id:42,user_id:++id+200,self_id:1,message_id:id,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
  a='';await engine.reply({event:e,question:q,send:async text=>{a=text;return {ok:true}}});
 }
 if(!a.includes(required)){console.log('miss',q,a.slice(0,100));errors++}
}
engine.close();
console.log('questions',examples.length,'failed',errors);
assert.equal(segment('盾三操作建议',2,cards),null);
assert.equal(segment('黑四分段笔记',1,cards),null);
if(errors)process.exitCode=1;
