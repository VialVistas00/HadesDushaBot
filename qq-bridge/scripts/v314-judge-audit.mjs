/** VM only. Isolated CPU copy of the same Qwen3-VL weights and class rubric.
 * No outbound client, raw user conversations or identity data. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {modelServer} from '../src/hades-live.js';
import {probes} from '../src/v3-judge.js';
import {evaluate} from '../src/v3-quality.js';
const config=JSON.parse(fs.readFileSync(path.resolve(process.argv[2],'brain-v2/vision.json'),'utf8').replace(/^\uFEFF/,''));
if(os.freemem()<10*1024**3)throw Error('insufficient memory for CPU probe');
try{os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL)}catch{}
const cases=process.argv.includes('--heldout')?(await import('./v314-judge-heldout.mjs')).heldout:[
 ...probes,
 ...[
  ['杖3怎么玩，详细一点','敌人出招时用神圣冲刺，利用反弹效果。','off_topic'],
  ['比较一代各个冲刺祝福','盾4投弹需要提前规划好祝福，先拿雅典娜的冲刺保命。','off_topic'],
  ['如何解锁与哈迪斯的好感度锁','宙斯的好感要等其他神谈及他。','off_topic'],
  ['手柄怎么玩盾3','一代盾3特攻选雷特，也能选战特。','off_topic'],
  ['对哈迪斯使用伴偶怎么解锁','先解放西西弗斯，花费4颗钻石解除契约就能给他送仙酒。','off_topic'],
  ['除了盾3还有哪些武器可以打50热','哈1 · 盾3 · 宙斯形态 · 50热，雷霆乱舞、双重雷击。','off_topic'],
  ['战冲的数值','神圣冲刺普通品质的初始伤害为10点。','off_topic'],
  ['利刃冲刺的面板','剑1的普攻三段分别是20、25、30。','off_topic'],
  ['杖1和2的构筑思路','杖1可以把蓄力攻击和特技穿插使用。','off_topic'],
  ['矛4的吸血怎么触发','先进入最终房间，再去找阿喀琉斯解锁隐藏形态。','off_topic'],
  ['杖3没蓝怎么办','手里没魔力就先用普通攻击过渡。拿到明光汇流后可以等法阵消散时回复魔力。','specific'],
  ['剧情上怎么真正击败提丰','先在坩埚施展魔物解离，接着再打一次提丰，战后拾取熵。','specific'],
  ['什么是酒特','一代的酒特是酒神特攻祝福「醉酒乱舞」。','specific'],
  ['一代战冲的数值','战冲也就是利刃冲刺，普通一级每击10点，基础攻击间隔是0.2秒。','specific'],
  ['杖1和杖2的构筑思路','杖1主打特技，可选光耀绝技；杖2先拿冰雪之环，配合魔宠的法阵。','specific'],
  ['盾3雷特怎么触发静电','先拿静电释放，打中后等敌人发动攻击再结算心惊胆战。','specific'],
  ['一代矛4回血怎么触发','要让蓄力横扫释放的旋刃命中敌人，普通戳刺不会吸血。','specific'],
  ['手柄怎么玩盾3','用左摇杆调整朝向，按特攻把盾扔到怪旁边，再绕侧面打普攻。','specific'],
  ['怎么解锁对哈迪斯使用伴偶','先让哈迪斯收下第4份蜜露，至少有两只伴偶，其中一只须来自受限的四位角色，再找他聊到授权。','specific'],
  ['盾3还有别的思路吗','看情况灵活应对，多熟悉敌人的招式。','generic']
 ].map(([question,answer,expected])=>({question,answer,expected}))
];
const server=modelServer({...config,gpu:false,port:18766},()=>{});
const out=[];
try{
 await server.ensure();
 for(const [i,p] of cases.entries()){
   const at=Date.now(),label=await server.judge(p);
   const verdict=evaluate({...p,source:'kb',evidence:{grounded:true,chars:p.answer.length}});
   out.push({i,expected:p.expected,label,ms:Date.now()-at,rule:verdict.verdict,issues:verdict.issues});
 }
 const neg=out.filter(x=>x.expected==='off_topic');
 const good=out.filter(x=>x.expected==='specific');
 console.log(JSON.stringify({n:out.length,exact:out.filter(x=>x.expected===x.label).length,
    offTopic:[neg.filter(x=>x.label==='off_topic').length,neg.length],
    vetoGood:good.filter(x=>['off_topic','abstain','generic'].includes(x.label)).map(x=>x.i),
    ruleVetoGood:good.filter(x=>['retry','gap'].includes(x.rule)).map(x=>x.i),
    missed:neg.filter(x=>x.label!=='off_topic'&&!['gap','retry'].includes(x.rule)).map(x=>x.i),
    slow:out.filter(x=>x.ms>1800).length,
    beforeDeadline:neg.filter(x=>x.ms>1800||!['off_topic','abstain','generic'].includes(x.label)).filter(x=>!['gap','retry'].includes(x.rule)).map(x=>x.i),
    effectiveVetoGood:good.filter(x=>['retry','gap'].includes(x.rule)||x.ms<=1800&&['off_topic','abstain','generic'].includes(x.label)).map(x=>x.i),
    p95:out.map(x=>x.ms).sort((a,b)=>a-b)[Math.ceil(out.length*.95)-1],
    mismatches:out.filter(x=>x.label!==x.expected).map(x=>[x.i,x.expected,x.label])}));
}finally{server.close()}
