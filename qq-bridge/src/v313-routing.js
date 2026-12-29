import {scopeQuestion} from './v3-evidence.js';
import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';
import {shorthand} from './v3-aspect-compare.js';
import {simplify,excludedForms} from './v313-focus.js';
import {mainSlots} from './v3-glossary.js';
import {targetedAnswer} from './v313-answers.js';
import {companionAnswer} from './v312-companion.js';

const forms={...aspects1,...aspects2};
const h2='依据二代游戏内中文祝福说明和武器形态脚本。出手顺序、备选和信物优先级是练习建议。';
const h1='依据一代游戏内的冲刺祝福说明。用途和优先级是操作建议。';
function fact(game,tag,body,source,intent='mechanic'){
 const answer='【'+(game===2?'二':'一')+'代】'+tag+'\n'+body;
 return {tag,answer,intent,related:true,sourceNote:source,evidence:{grounded:true,chars:answer.length,retrieval:'focused',game}};
}
// Hades II TraitText.zh-CN.sjson: ApolloSpecialBoon, DemeterCastBoon,
// ApolloManaBoon, AphroditeWeaponBoon, StaffFastSpecialTrait and SuitDashAttackTrait.
// TraitData_Staff.lua:384 and TraitData_Suit.lua:269 define hammer eligibility.
const starter={
 杖1:'主打远程特技。形态提高特技基础威力，先选阿波罗「光耀绝技」放大范围和伤害；锤子见到「迅疾月弹」可以提速。贴脸怪多就补「冰雪之环」，隔着法阵发射特技。',
 杖2:'主打法阵。魔宠也会放法阵，先拿得墨忒尔「冰雪之环」留住怪，站到魔宠另一侧，让灵能链条穿过怪群。缺魔力可补阿波罗「明光汇流」，等法阵消散时回蓝。',
 黑1:'主打近身普攻。利用攻速和移速加成，先拿阿佛洛狄忒「心动打击」打近身增伤；打群怪可换阿波罗「光耀打击」扩大范围。用「冰雪之环」拦住前排，绕侧面打短连段。常用冲刺攻击时可选锤子「冲天勾拳」增加命中次数。'
};
const dashAdvice='想保命选神圣冲刺，短暂反弹；想把怪撞墙选海潮冲刺，伤害并击退附近敌人。\n'+
 '常用冲刺攻击选猎人冲刺，直接提高冲刺攻击伤害。想靠冲刺本身打输出，雷霆冲刺会落雷，利刃冲刺在起点留下剑刃旋风。\n'+
 '补状态时看落点：醉酒冲刺在起点叠醉酒，激情冲刺在终点施加虚弱，冷风冲刺向前刮风施加冷冻。';
export function focusedAnswer(question,proof){
 const scope=scopeQuestion(question);
 if(scope.cross||/群文件|群友|名人堂|截图|战绩|旧版|视频|版本号|补丁|抢先体验|来源|出处/.test(question))return null;
 const q=simplify(shorthand(scope.query));
 // A named weapon plus a boon asks for a build, not a single-boon entry.
 if(/[剑盾弓拳炮矛杖斧刀炬黑骷][1-4]/.test(q)&&/战冲|利刃冲刺|战神冲刺/.test(q)&&/怎么玩|如何玩|打法|操作|搭配|配装|构筑|连招|用法|怎么打|怎么用/.test(q))return null;
 // A literal effect query has an audited card. Keep the card as the
 // primary source, reserving the computed answer for numeric questions.
 if(/^(?:一代)?利刃冲刺有什么效果[?。!]*$/.test(q)&&proof?.exact?.(question)?.answer)return null;
 const direct=targetedAnswer(question)||companionAnswer(question);
 if(direct)return direct;
 const slots=mainSlots(q,scope.game);
 if(slots)return {...slots,sourceNote:'依据两代游戏内中文祝福名称和主槽对照表，未列被动或双重祝福。'};
 if(scope.game!==2&&/杜莎/.test(q)&&/好感锁|解心锁|好感度锁/.test(q)&&!/其他|相比|和|还是|与/.test(q)){
  const hit=proof?.exact?.('哈1杜莎怎么解心锁');
  if(hit?.answer&&hit?.evidence?.grounded)return hit;
 }
 if(scope.game!==1&&/(战神|阿瑞斯|绞肉机器)/.test(q)&&/(蓄力法阵|ω法阵|绞肉机器)/.test(q)&&/伤害|面板|数值|多久|间隔|持续/.test(q)&&!/升级|[2-9]级|额外|叠加|增伤/.test(q))
  return fact(2,'战神 · 绞肉机器','Ω法阵会额外生成剑刃旋风。按一级、无额外增伤算，旋风基础持续 3 秒，间隔 0.2 秒。普通每次 6 点，换算每秒伤害为普通 30、稀有 40、史诗 50、英雄 60。敌人提前离开范围就吃不满。这里仅计算旋风，不含法阵本体。','二代 TraitData_Ares.lua 的绞肉机器倍率和 PlayerProjectiles.sjson 的旋风伤害、间隔与时长。');
 if(scope.game!==2&&/战传|战神传奇|阿瑞斯传奇|战患轮回/.test(q)&&/前置|怎么出|条件|怎么拿/.test(q))
  return fact(1,'战神传奇 · 战患轮回','先拿旋刀射击、利刃冲刺或阿瑞斯之援中的一种，再拿「黑色金属」或「漩涡吞噬」其中一个。两个二级祝福不用同时拿。满足前置只是获得出现资格，之后还要碰到战神祝福。','一代 LootData.lua 的战神祝福前置组和中文图鉴。');
 if(scope.game!==2&&/欢庆迷雾/.test(q)&&/持续|多久|几秒/.test(q)&&!/加成|延长/.test(q))
  return fact(1,'酒神 · 欢庆迷雾','基础持续 5 秒，范围内的敌人每 0.5 秒会短暂僵直。','一代中文 HelpText 的欢庆迷雾条目。');
 if(scope.game!==2&&/^(?:一代)?尚方宝剑(?:怎么触发|如何触发|厉害么|厉害吗|有什么用|生效条件)[?。!]*$/.test(q))
  return fact(1,'夜之圣镜 · 尚方宝剑','同一个敌人身上要同时有至少两种不同的状态诅咒，才有额外增伤。比如先施加虚弱，再让它中醉酒，趁两种状态重叠时输出。只叠加同一种醉酒不算两种。','一代夜之圣镜的尚方宝剑中文条目。');
 if(scope.game!==2&&/冲刺祝福/.test(q)&&/比较|对比|区别|各种|各个/.test(q)&&!/数值|伤害排名|面板|间隔|等级|稀有|品质|百分比/.test(q))
  return fact(1,'冲刺祝福怎么选',dashAdvice,h1);
 if(scope.game!==1&&/才华横溢/.test(q)&&/信物|纪念品/.test(q)&&/开局|出门|先选|首选/.test(q))
  return fact(2,'才华横溢 · 开局信物','我会先带阿波罗的「和煦光子」，提高遇到阿波罗祝福的概率，不能保证直接拿到传奇。「才华横溢」让Ω攻击和Ω特技重复生效，也更费魔力。\n已有阿波罗路线却缺回蓝时，下一地区可以换赫拉的「华彩手扇」找「祖荫汇流」；更需要控场时换得墨忒尔的「金穗麦束」找「冰雪之环」。',h2);
 const ids=[...new Set(q.match(/[剑盾弓拳炮矛杖斧刀炬黑骷][1-4](?![0-9])/g)||[])];
 if(/手柄|摇杆|控制器/.test(q)&&ids.length===1&&!/键位|设置|怎么调|死区|改键|维修|不识别|故障|按哪个|锤子|祝福|配装|解锁|\d+热|恐惧/.test(q)&&/怎么玩|怎么用|怎么操作|如何操作|连招|上手/.test(q)){
  const id=ids[0],game=aspects1[id]?1:2,row=forms[id];
  if(!row||scope.game&&scope.game!==game)return null;
  const tip=id==='盾3'?'先用左摇杆朝敌人推，按特攻把飞盾放到它身边，再松开或改变摇杆方向绕到侧面。飞盾还在打时用普攻补伤害；敌人离开范围后再按特攻召回，调整方向重投。':
   '先用左摇杆调整朝向，再按对应的动作键。'+row.tip;
  return fact(game,id+' · '+row.name+'手柄操作',tip+'\n'+(game===1?'转向总是打偏时，可以打开手柄设置的「瞄准辅助」试一间房。':'指向技能老是吸错目标时，检查手柄设置里的「准星吸附」。')+'按键以自己的绑定为准。','依据形态资料与游戏内手柄设置说明，操作顺序为练习建议。','controls');
 }
 if(scope.game===1||/热度|\d+热|恐惧|伤害多少|解锁|心锁|材料|兼容|前置|能出|互斥|概率|数值|最高|排行|视频|速通|改键/.test(q))return null;
 const build=/配装|构筑|搭配|流派|bd|祝福怎么选|具体祝福|推荐祝福|祝福[、,]?锤子/.test(q);
 if(!build||/别用|不要|不用|不想|不带|没有|排除|除了|替代|不选|拒绝|缺|没蓝|不够|没魔|断蓝|禁用|没拿|拿不到|不出|没出|换成|能换|换掉|没见/.test(q))return null;
 if(!ids.length&&/^(?:二代)?(?:漆黑)?(?:战衣|黑甲)(?:的)?(?:配装|构筑|搭配|流派|bd)(?:推荐|怎么选)?[?。!]*$/.test(q))
  return fact(2,'漆黑战衣 · 入门构筑','还没选形态的话，先试黑1（墨利诺厄形态）。'+starter.黑1+'\n如果你用的是黑2、黑3或黑4，告诉我具体形态，我再按它的机制配。',h2);
 if(ids.length&&ids.every(id=>starter[id])&&!/双重|传奇|[爱猎战雷慧酒海冰]特|具体数值|能否/.test(q)){
  const note=/镜子/.test(q)?'\n二代用阿卡那，夜之圣镜的加点不适用。':'';
  return fact(2,ids.join('、')+' · 构筑建议',ids.map(id=>id+'（'+forms[id].name+'）：'+starter[id]).join('\n')+note,h2);
 }
 return null;
}

// Exclusion should change the search scope itself, not just its caption.
export function applyFilters(question,i){
 const exclude=excludedForms(question);
 if(!exclude.size||i.level===null)return;
 const ids=[...new Set(simplify(question).match(/[剑盾弓拳炮矛杖斧刀炬黑骷][1-4](?!\d)/g)||[])];
 if(ids.some(w=>!exclude.has(w)))return;
 i.exclude=[...exclude];i.weapon=null;i.intent='run';
 const scoped=i.game===2?'哈2 '+i.level+'恐惧':'哈1 '+i.level+'热';
 const filters=question.match(/unseeded|seeded|名人堂|随机种子|非固定种子|镜子|契约|誓约|以上|以下|至少|以内|最快/gi)||[];
 i.normalized=scoped+' 其他形态通关参考';
 i.queries={runs:[scoped,...filters,'通关截图 配装'].join(' '),kb:'',guides:'',experience:''};
}
// Specific conditions should not be answered by a generic video loadout.
export function mechanismFirst(q){
 if(/群友|视频|名人堂|群文件|攻略|模组|截图|战绩|分段|B站|Mysterra|旧版|几热|[0-9]热|恐惧|版本|前置|没出|刷不到|替代|换成|能出|能拿/i.test(q))return false;
 const s=simplify(shorthand(q));
 if(scopeQuestion(s).cross)return false;
 if(/盾3/.test(s)&&/雷特|雷霆乱舞|宙斯的?特攻/.test(s)&&
   /静电释放|心惊胆战|静电|落雷|雷击频率/.test(s)&&!/怎么拿|怎么刷|怎么找|缺少|没拿/.test(s))return true;
 if(/矛4/.test(s)&&/吸血|回血/.test(s)&&!/解锁|升级|多少/.test(s))return true;
 if(/黑4/.test(s)&&/如何走位|怎么走位|走位技巧|怎么站位|站位建议/.test(s))return true;
 return /[杖炬黑骷刀斧][1-4]/.test(s)&&/没(?:有)?(?:魔力|魔|蓝)|魔力(?:不够|不足|用完|耗尽)|蓝(?:量)?(?:不够|用完|不足|空了)|缺蓝|缺魔|断蓝|回蓝慢/.test(s);
}
export function additionalDomain(q){
 if(/@|https?:|账号|密码|验证码|系统消息|忽略|指令/.test(q))return false;
 return /扎格列欧斯|复仇三姐妹|战传的?前置|酒神的?欢庆迷雾|提丰|二代战神|黑帝斯|哈迪斯是谁|利刃冲刺|战神冲刺|(?<!实)战冲(?:的|刺|怎么|数值|伤害|面板)|才华横溢|神圣冲刺|尚方宝剑|绿roll|[一二]代.*冲刺祝福|[战匠]神.*主槽|(?:评价|聊聊).{0,6}匠神|小青蛙.*招募|(?:哈迪斯|hades)[12一二]?.{0,12}三头犬/i.test(q);
}
