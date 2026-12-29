/** Full-path checks: real preview, real evidence and final review. The only
 * sender is a string capture. By default the Python model is unavailable.
 * --live calls the already running loopback Hades API for uncovered requests. */
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer,askKnowledge} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';
import {withFeedbackFooter,FEEDBACK_FOOTER} from '../src/v313-footer.js';
import {videoAnswer} from '../src/v32-video.js';
import {pathToFileURL} from 'node:url';

const tests=[
 ['杖3蓄力时没魔了怎么办',/明光汇流/,/法阵本身不等于回蓝/],
 ['杖3没蓝了用法阵还是继续蓄力',/拿到阿波罗/,/先停下蓄力/],
 ['问下盾3雷特配静电释放要注意什么',/雷霆乱舞/,/敌人发起攻击/],
 ['盾三雷特落雷有冷却吗',/0\.2 秒/,/全局/],
 ['一代矛4的回血怎么触发',/旋刃/,/普通戳刺/],
 ['我用战衣四，新手如何走位',/湿婆/,/侧面/],
 ['怎么在剧情上真正击败提丰',/魔物解离/,/时间消逝/],
 ['魔物解离需要什么材料',/玄象砂/,/吉加罗斯/],
 ['吉加罗斯怎么获得',/卧室/],
 ['厄运能吃到尚方加成吗',/伤害结算/,/至少两种/],
 ['厄运能触发尚方吗',/厄运/,/状态/],
 ['仁慈解脱的额外40点伤害吃尚方吗',/40/,/尚方/],
 ['扎格列欧斯的配偶是谁',/固定配偶/,/塔纳托斯/],
 ['介绍一下复仇三姐妹',/墨纪拉/,/提西福涅/],
 ['扎格列欧斯是谁',/冥界王子/],
 ['哈迪斯是谁',/主角/,/冥王/],
 ['一代战冲的数值',/利刃冲刺/,/间隔/],
 ['3级史诗利刃冲刺的面板',/24/],
 ['二代战神蓄力法阵的数值',/绞肉机器/,/30/],
 ['杖3怎么玩（详细点）',/摩墨斯/,/横竖皆祸/],
 ['Mysterra的视频教了我们什么',/Mysterra/,/盾冲连击/],
 ['视频中盾3怎么玩',/盾冲连击/],
 ['视频里盾3怎么玩',/盾冲连击/],
 ['如何解锁对哈迪斯使用伴偶',/已获授权/],
 ['炬1的技能干嘛的',/墨利诺厄/,/暴击/],
 ['矛4怎么解锁',/阿喀琉斯/],
 ['2代爱神祝福',/心动打击/],
 ['酒神的欢庆迷雾能持续多久',/5 秒/],
 ['除了盾3还有哪些能冲50热容易一点',/50热/,/已排除/]
];
const chains=[
 [['战冲的数值',/利刃冲刺/],['那3级史诗呢',/24/],['那持续多久',/持续 1 秒/]],
 [['杖3怎么玩',/摩墨斯/],['那没蓝呢',/明光汇流/]],
 [['怎么在剧情上真正击败提丰',/魔物解离/],['配方呢',/赫卡忒/],['缺吉加罗斯怎么办',/卧室/]],
 [['盾3雷特怎么玩',/雷霆乱舞/],['详细点',/雷特/],['不是神圣冲刺，我问战冲一跳多少',/利刃冲刺/]]
];
const state=path.resolve(process.argv[2]||'state/v3-build/fixture');
const kb=path.resolve(process.argv[3]||'../hades-kb/v5');
const live=process.argv.includes('--live');
const {learner,close}=regressionBrain(state);
const videoDir=pathToFileURL(path.join(state,'v33')+path.sep);
const proof=loadEvidence(kb);
const mock=async(_,init)=>{
 const code='import sys,json,dusa_router as r\nq=json.load(sys.stdin)["question"]\nprint(json.dumps(r.ask(q,lambda q:False,lambda *a:"UNKNOWN",lambda _:("",0)),ensure_ascii=False))';
 const p=spawnSync(process.env.HADES_PYTHON||'python',['-B','-X','utf8','-c',code],{cwd:kb,input:init.body,encoding:'utf8'});
 if(p.status!==0)throw Error('fixture unavailable');
 return {ok:true,json:async()=>JSON.parse(p.stdout)};
};
let apiCalls=0,count=0,failures=[];
const reviewer=createReviewer({group:42,lookup:learner.lookup,proof,schedule:false,
 videoLookup:q=>videoAnswer(q,videoDir),
 ask:async q=>{apiCalls++;return askKnowledge(q,{request:live?fetch:mock,timeout:30000})},
 ledger:{record(){},preference(){},feedback(){}}});
try{
 let user=10;
 for(const chain of [...tests.map(row=>[row]),...chains]){
  user++;
  for(const [q,...must] of chain){
  let output='';
  const event={self_id:1,user_id:user,group_id:42,message_id:++count,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
  const signal=reviewer.observe(event);
  const entry=await reviewer.reply({event,question:q,signal,initial:await learner.preview(q),send:async a=>{
    output=withFeedbackFooter(a);
    return {ok:true,replyIds:[1000+count]};
  }});
  if(entry?.status!=='sent'||entry.source==='fallback'||!must.every(re=>re.test(output))||
     (q.startsWith('除了盾3')&&output.includes('盾3'))||!output.endsWith(FEEDBACK_FOOTER))
    failures.push({q,route:entry?.source,issues:entry?.issues,preview:output.slice(0,65)});
  }
 }
}finally{reviewer.close();close()}
console.log(JSON.stringify({mode:live?'loopback':'fixture',count,apiCalls,failures}));
if(failures.length)process.exitCode=1;
