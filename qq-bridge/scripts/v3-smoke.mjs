import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';
import {screenPolicies} from '../src/v3-gate.js';

const state=path.resolve(process.argv[2]||'state'),dir=process.argv[3];
if(!dir)throw Error('Pass the bridge state directory and the V5 directory');
const proof=loadEvidence(dir);
assert.ok(proof.size>=1000);
const {learner,close}=regressionBrain(state);
const samples=[
 ['盾三怎么打64热',/盾3.*64热/,/无法进行近身/],
 ['哪种组合？赫斯提亚和赫拉的双重祝福',/炽烈光环/],
 ['哈二神圣冲刺伤害是多少',/25 点/,/【一代】/],
 ['一代神圣冲刺伤害是多少',/16 点/,/【二代】/],
 ['一代神圣冲刺反弹持续多久',/没列出|还没查到/,/0\.175/],
 ['群文件弓二锤子怎么选',/致命齐射/],
 ['热度名人堂盾三64热',/19:35.66/],
 ['统计名人堂各武器',/292 局/],
 ['盾四70热通关截图',/没有符合条件/,/匹配 [1-9]/],
 ['查资料 极端措施4二阶段回血',/罐子/],
 ['关羽形态怎么解锁',/阿喀琉斯/],
 ['矛4升满要多少泰坦血',/15 滴/]
];
const answers=[];
try{
  const report=await screenPolicies({preview:learner.preview,lookup:learner.lookup,proof});
  console.log('gates',report.passed,report.cases,report.failures,report.approved.length);
  assert.equal(report.passed,report.cases);
  const reviewer=createReviewer({group:'42',lookup:learner.lookup,proof,ledger:{record(){},preference(){return null;},feedback(){}},
    ...(!process.argv.includes('--with-kb')?{ask:async()=>({related:false})}:{})});
  for(const [n,[q,must,avoid]] of samples.entries()){
    let answer='';
    const event={self_id:1,user_id:n+2,group_id:42,message_id:n+10,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
    const result=await reviewer.reply({event,question:q,initial:await learner(event),send:async a=>{answer=a;return {ok:true,replyIds:[200+n]}}});
    if(!must.test(answer)||avoid?.test(answer)||result?.status!=='sent')throw Error('Scenario '+n+' failed: '+result?.source+' '+result?.issues);
    answers.push([result.source,result.score]);
  }
  console.log('V3 verified',answers.length,'synthetic turns, no messages sent');
}finally{close()}
