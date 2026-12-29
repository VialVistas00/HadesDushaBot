import {scopeQuestion} from './v3-evidence.js';

const dashSources=[
 'Game/Text/zh-CN/HelpText.zh-CN.sjson:1184-1192','Game/Text/zh-CN/HelpText.zh-CN.sjson:1224-1226',
 'Game/Projectiles/PlayerProjectiles.sjson:4501-4520','Scripts/TraitData.lua:1-9',
 'Scripts/TraitData.lua:10383-10463','Scripts/TraitData.lua:10631-10730',
 'Scripts/UpgradeChoice.lua:898-901','Scripts/TraitScripts.lua:253-268','Scripts/TraitScripts.lua:317-338',
 'Scripts/TraitScripts.lua:345-387','Scripts/TraitScripts.lua:440-463','Scripts/TraitScripts.lua:491-503',
 'Scripts/TraitScripts.lua:577-581','Scripts/TraitScripts.lua:694-707','Scripts/UtilityScripts.lua:973-976'
];
const heartSources=[
 'Scripts/GiftData.lua:173-183','Scripts/GiftScripts.lua:191-210','Scripts/NPCData.lua:3213-3220',
 'Scripts/NPCData.lua:4625-4660','Scripts/NPCData.lua:46793-46799','Scripts/RunManager.lua:4811-4829',
 'Game/Text/zh-CN/HelpText.zh-CN.sjson:9045-9047','Game/Text/zh-CN/HelpText.zh-CN.sjson:10589-10591'
];
function hit(tag,intent,answer,sources){
 return {tag,intent,answer,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'targeted',
  sources:sources.map(s=>'hades1/'+s)}};
}

function heart(q){
 // A game title alone does not establish which character the user means.
 if(!/(哈迪斯|黑帝斯|hades|冥王|老爹|老爸|父亲|爹爹)/.test(q)||
    !/心锁|锁心|爱心|好感|羁绊|解心|解开锁|开锁|送礼|蜜露|死者印记/.test(q))return null;
 const rest=q.replace(/哈迪斯|黑帝斯|hades|冥王|老爹|老爸|父亲|爹爹|本人|自己|这个角色|这个人/g,'')
  .replace(/好感度?|心锁|锁心|爱心|羁绊|锁住|送礼|赠送|蜜露|死者印记|任务|剧情|对话|第[一二12]/g,'')
  .replace(/请问|咨询|想问|问下|帮我|告诉我|一下|为什么|为啥|怎么|如何|怎样|什么时候|什么|需要|条件|前置|通关|之后|触发|开启|提升|增加|获得|拿到|继续|一直|才能|可以/g,'')
  .replace(/[和与跟的给要还才没吗啊呢呀咋办开锁心颗个是了在再能让不送瓶次封掉解除做]/g,'');
 if(rest)return null;
 return hit('哈迪斯心锁','bond',[
  '【一代】哈迪斯的好感锁在第 2 份礼物前。先确认给他送过 1 瓶蜜露、看完主线结局，并在家里跟珀尔塞福涅完成回家后的首次对话。',
  '结局和这次母子对话都要过去至少 2 轮。之后回家多找老爹聊天，等他问你为什么要把王后带回来。这段对话才会解开心锁，第 2 次送礼可拿到「死者印记」。'
 ].join('\n'),heartSources);
}

// The first copy uses its rarity multiplier. Each Pom adds a separately
// rounded, diminishing increment with no rarity argument (UpgradeChoice.lua).
function dash(q){
 if(!/(?:利刃|阿瑞斯的?|战神的?)冲刺|战冲刺?/.test(q))return null;
 if(/实战冲|对比|相比|区别|前置|怎么出|怎么拿|和谁|哪[个种]好|怎么搭|配装|视频|攻略|冷却|无敌|反弹|帧数|攻速加成|装备|锤子|双重|传奇|漩涡吞噬|额外|加成后|总伤害|打满|全中|秒伤|dps|锋刃奔行|下落的?利剑/.test(q))return null;
 const usage=/怎么用|怎么玩|怎么使|如何使|如何用|用法|操作|技巧|打法/.test(q);
 if(!usage&&!/面板|数值|数据|几级|[一二三四五六七八九十\d]级|稀有|史诗|英雄|初始|伤害|每击|每跳|每次|间隔|一次|多久|频率|多长|几秒|持续|多少|触发|多快|攻速|几段|几下|几跳|几次|效果/.test(q))return null;
 if(/(?:神圣|雷霆|潮汐|酒神|爱神|海神|雅典娜|宙斯|猎神|赫尔墨斯|赫尔墨士|慧|雷|猎|爱|海|酒)冲|利刃射击|旋刀射击|战投|战普|战特/.test(q))return null;
 const levels=[...q.matchAll(/([一二三四五六七八九十百\d]+)级|lv\.?(\d+)/g)].map(m=>m[1]||m[2]);
 const level=!levels.length?1:/^\d+$/.test(levels[0])?Number(levels[0]):'一二三四五六七八九十'.indexOf(levels[0])+1;
 if(levels.length>1||level<1||level>10||/满级|层数|满层|级别上限/.test(q))
  return {tag:'利刃冲刺',intent:'number',gap:'这组等级的利刃冲刺面板还未核实。可以给出单个等级和品质吗？'};
 const gains=Array.from({length:level-1},(_,n)=>Math.round(10*Math.max(0.2,0.6*0.7**n)));
 const bonus=gains.reduce((a,b)=>a+b,0);
 const tiers=['普通','稀有','史诗','英雄'],base=[10,12,14,16];
 const picked=tiers.map((name,k)=>q.includes(name)?k:-1).filter(k=>k>=0);
 const lines=['【一代】战冲「利刃冲刺」在冲刺起点留下剑刃旋风。'];
 if(picked.length===1&&!/各品质|各稀有度|各等级/.test(q)){
  const k=picked[0];
  lines.push(tiers[k]+level+'级面板每击 '+(base[k]+bonus)+' 点。'+(level>1?'按石榴逐级升级计算，'+[base[k],...gains].join(' + ')+' = '+(base[k]+bonus)+'。':''));
 }else lines.push(level+'级面板每击伤害，'+tiers.map((name,i)=>name+' '+(base[i]+bonus)).join('、')+' 点。');
 lines.push('基础攻击间隔 0.2 秒，持续 1 秒。实际命中取决于敌人在旋风里停留多久，「漩涡吞噬」还会延长持续时间。');
 if(usage)lines.push('贴近敌人再斜向冲开，把旋风留在它脚下。打追兵可以边退边冲，让它沿你的撤退路线穿过旋风。');
 return hit('利刃冲刺',usage?'effect':'number',lines.join('\n'),dashSources);
}
export function targetedAnswer(question){
 if(typeof question!=='string'||question.length>300)return null;
 const scope=scopeQuestion(question);
 if(scope.cross||scope.game===2)return null;
 const q=scope.query.toLowerCase().replace(/一代|[\s，。!?！？、,「」()]/gu,'');
 if(/旧版|抢先|mod|模组|补丁|恐惧|墨利诺|群友|群文件|截图|名人堂|原视频|史料|版本/.test(q))return null;
 return heart(q)||dash(q);
}
