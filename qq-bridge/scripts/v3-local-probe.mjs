/** Optional local integration probe. No QQ APIs are opened. Only the synthetic
 * fixed questions below are sent to the loopback KB; output is aggregate only. */
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer,askKnowledge} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';
const [state,cardDir]=process.argv.slice(2);
if(!cardDir)throw Error('Usage: node v3-local-probe.mjs STATE V5');
const cases=[
 ['神圣冲刺反弹多久','abstain',/0\.175|哪一代|二代|没列出|没有|确认/],
 ['哈二神圣冲刺反弹几秒','kb',/0\.175/],
 ['一代神圣冲刺反弹几秒','fallback',/没列出|未写|不确定|没查到/],
 ['一代弓四能出致命齐射吗','kb',/互斥/],
 ['剑二暴击概率是多少','kb',/15%/],
 ['哈一剑2升级需要多少泰坦之血','kb',/15 滴/],
 ['哈二地表掉血怎么办','kb',/解开宿命羁绊/],
 ['哈2赫拉和赫斯提亚双重祝福叫什么','kb',/炽烈光环/],
 ['哈二神圣冲刺伤害是多少','kb',/25 点/],
 ['哈迪斯一代盾四能拿爆裂回旋吗','check',/爆裂回旋|无法|没查到|不确定|还没/],
 ['哈一泰坦之血怎么获得','check',/泰坦之血|泰坦血|首领|商店|无法|没查到|暂时/],
 ['怎么去地表','kb',/畅通无阻/],
 ['一代神圣冲刺和二代有什么区别','check',/一代|二代|两代|没查到|暂时/],
 ['哈迪斯1 帝王形态的神圣冲刺能提高友情值吗','unsupported',/没查到|无法|不足|没有|核对|不确定/],
 ['哈2弓二怎么玩','fallback',/对不上|哪一代/],
 ['哈二法阵伤害是如何计算的','check',/法阵|没查到|暂时/],
 ['群友盾三怎么打64热','runs',/64热/],
 ['我该怎么打50热','runs',/50热/],
 ['盾三64热的通关截图里镜子怎么点','runs',/封镜/],
 ['哈二双刀32恐惧截图','fallback',/没有符合/],
 ['给我一张截图','none',/^$/],['普通聊天 今天天气怎么样','none',/^$/],
 ['我在看电影，推荐下科幻片','none',/^$/],
 ['不是游戏问题，今天吃啥','none',/^$/ ],
 ['哈二杖一和杖二怎么选','kb',/魔宠/],
 ['二代女巫之杖推荐哪个形态','kb',/摩墨斯/],
 ['名人堂罗摩最快截图','runs',/弓4/],
 ['宙斯盾五十热最快通关记录','runs',/50热/],
 ['哈2朱庇特形态有多少伤害','check',/无法|没查到|还没|不确认|没找到|不足|确认/],
 ['弓二的锤子推荐','guides',/致命齐射/],
 ['哈一赫拉弓怎么配','guides',/弓3|赫拉/],
 ['群友盾四投弹怎么装填','check',/冲|投弹|装填/],
 ['盾三五十热怎么打','runs',/飞盾/],
 ['哈二神圣冲刺的反弹窗口多久','kb',/0.175/],
 ['二代喀耳刻杖怎么操作','kb',/魔宠/],
 ['哈2如何用手柄调整准星速度','kb',/准星/],
 ['哈迪斯1玩的弓2，用哪个祝福','check',/特攻|没查到|没有|先拿/],
 ['哈2火神和赫拉双重是什么','kb',/炽烈光环/],
 ['一代弓四可以出致命齐射吗','kb',/互斥/],
 ['不想再看攻略，我想打好盾三50热','check',/盾3|盾三/],
 ['不说游戏，不是哈迪斯，想聊天气','none',/^$/],
 ['群友今天在聊什么电影','none',/^$/],
 ['群里问，哪一代的热度最高？','check',/热|恐惧|哪一代/],
 ['一代的弓2没有泰坦血好用吗','check',/泰坦|升级|血|资料|没查到/],
 ['图里的武器能推算胜率吗','check',/胜率|不能|无法|不确定/],
 ['哈迪斯二代的热带气旋双重祝福前置','kb',/热带气旋/],
 ['这种操作简称AC是什么意思','check',/取消|动作|无法|不确定/],
 ['群友法杖一怎么配','check',/法杖|杖1|特技/]
];
const {learner,close}=regressionBrain(state);
const proof=loadEvidence(cardDir);
const out=[],failures=[];
let calls=0;
const review=createReviewer({group:'42',lookup:learner.lookup,proof,
  ledger:{preference(){},record(){},feedback(){}},
  ask:async(q,opts)=>{calls++;return askKnowledge(q,{timeout:Math.min(38000,opts.timeout)})}});
try{
if(cases.filter(Boolean).length!==48)throw Error('Probe list incomplete');
for(const [n,[question,expected,must]] of cases.entries()){
 const event={user_id:n+10,self_id:1,group_id:42,message_id:n+1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
 const start=Date.now();
 let ans='';
 const t=await review.reply({event,question,initial:await learner(event),send:async s=>{ans=s;return {ok:true}}});
 const source=t?.source||'none';
 const ok=!t?.error&&must.test(ans)&&(['check','abstain'].includes(expected)||source===expected||expected==='unsupported'&&source==='fallback');
 out.push({source,ms:Date.now()-start,ok});
 if(!ok)failures.push({question,expected,source,answer:ans.slice(0,130),issues:t?.issues,error:t?.error});
}
}finally{close()}
console.log(JSON.stringify({total:out.length,passed:out.filter(r=>r.ok).length,kbCalls:calls,failures,slowestMs:Math.max(...out.map(r=>r.ms))},null,2));
if(failures.length)process.exitCode=1;
