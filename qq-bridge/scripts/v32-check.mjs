import fs from 'node:fs';
import {createReviewer} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';
import {regressionBrain} from './v3-regression.mjs';
import {tutorials,videoAnswer} from '../src/v32-video.js';
const {learner,close}=regressionBrain(process.argv[2]);
const engine=createReviewer({group:42,proof:loadEvidence(process.argv[3]),lookup:learner.lookup,ledger:{preference:()=>null,record(){},feedback(){}},ask:async()=>({related:false})});
const examples=[
 ['哈2战衣四AC怎么接特技','湿婆AC技术怎么练','第三段'],
 ['B站全武器键鼠连招','Mysterra全武器视频讲了什么','鼠标'],
 ['盾三盾冲连击怎么练','B站宙斯盾连招','反向'],
 ['弓AC怎么练','Mysterra弓的操作视频','短蓄'],
 ['炮三狙击连招怎么按','炮3普换特','手动换弹'],
 ['矛二暴雨RDS操作','B站矛2教学','冲锋陷阵'],
 ['关刀AC怎么练','关羽打冥王的教学视频','冲刺']
];
let n=0,pass=0;
for(const [i,[one,two,need]] of examples.entries())for(const question of [one,two]){
 const event={group_id:42,message_id:++n,user_id:100+n,self_id:1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
 let text='';
 const r=await engine.reply({question,event,initial:await learner.preview(question),send:async s=>{text=s;return {ok:true}}});
 const ok=text.includes(tutorials[i][3])&&text.includes(need);
 if(!ok)console.log(question,r?.source,r?.issues,text.slice(0,55));
 pass+=Number(ok);
}
const negatives=['二代关羽AC怎么练','一代湿婆AC技术','旧版弓AC技术','群友盾三截图','炮三怎么解锁','B站关刀和弓AC对比','我今天看了个电影','关羽视频多少秒','弓AC视频胜率'];
const errors=negatives.filter(q=>videoAnswer(q));
console.log({pass,n,errors});if(pass!==n||errors.length)process.exitCode=1;
engine.close();close();
