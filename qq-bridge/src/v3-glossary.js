// Closed vocabulary for definition questions. Never echo a nickname or an
// unknown term. Only accept a whole term; advice, numbers and prerequisites
// stay with the guide, duo and evidence handlers.
//
// H1 order and names: v5 identity cards, WeaponUpgradeData.lua.
// H2 order: WeaponUpgradeData.lua 54–96. Labels: TraitText.zh-CN.sjson
// Weapon* and *Aspect entries. The number means display order, not rank.
const first={
  剑:['冥界之刃','扎格列欧斯','涅墨西斯','波塞冬','亚瑟'],
  矛:['永恒之矛','扎格列欧斯','阿喀琉斯','哈迪斯','关羽'],
  盾:['混沌之盾','扎格列欧斯','卡俄斯','宙斯','贝奥武夫'],
  弓:['索心弓','扎格列欧斯','喀戎','赫拉','罗摩'],
  拳:['双子之拳','扎格列欧斯','塔罗斯','得墨忒尔','吉尔伽美什'],
  炮:['狮鹫坚炮','扎格列欧斯','厄里斯','赫斯提亚','路西法']
};
const second={
  杖:['女巫之杖','墨利诺厄','喀耳刻','摩墨斯','阿努比斯'],
  刀:['姊妹双刃','墨利诺厄','阿尔忒弥斯','潘','摩莉甘'],
  炬:['暗影之炬','墨利诺厄','摩罗斯','厄俄斯','苏帕伊'],
  斧:['月石之斧','墨利诺厄','卡戎','塔纳托斯','涅伽尔'],
  颅:['银白之颅','墨利诺厄','美狄亚','珀尔塞福涅','海拉'],
  甲:['漆黑战衣','墨利诺厄','塞勒涅','倪克斯','湿婆']
};
const nicknames=new Map(Object.entries({
  关刀:'矛4',关羽矛:'矛4',亚瑟剑:'剑4',喀戎弓:'弓2',赫拉弓:'弓3',罗摩弓:'弓4',
  宙斯盾:'盾3',贝奥武夫盾:'盾4',路西法炮:'炮4',潘刀:'刀3',卡戎斧:'斧2',死神斧:'斧3'
}));

// v5 effect cards and H1 HelpText.zh-CN.sjson, H2 TraitText.zh-CN.sjson.
// Keep slot order explicit: the cast and sprint slots differ by game.
const slots=[
  {keys:'普特投冲大',labels:['普攻','特攻','投弹','冲刺','援助'],boons:{
    雷:'闪电攻击 雷霆乱舞 雷霆射击 雷霆冲刺 宙斯之援',
    海:'暴风攻击 暴风乱舞 洪水射击 海潮冲刺 波塞冬之援',
    爱:'心碎攻击 心碎乱舞 倾心一箭 激情冲刺 阿弗洛狄忒之援',
    战:'致命诅咒 痛苦诅咒 旋刀射击 利刃冲刺 阿瑞斯之援',
    慧:'神圣攻击 神圣乱舞 杀阵射击 神圣冲刺 雅典娜之援',
    猎:'致命攻击 致命乱舞 会心一击 猎人冲刺 阿尔忒弥斯之援',
    酒:'醉酒攻击 醉酒乱舞 致幻射击 醉酒冲刺 迪奥尼索司之援',
    冰:'冰霜攻击 冰霜乱舞 水晶射击 冷风冲刺 得墨忒尔之援'
  }},
  {keys:'普特阵跑蓝',labels:['攻击','特技','法阵','奔跑','回蓝'],boons:{
    雷:'雷霆打击 雷霆绝技 风暴之环 电掣奔行 离子汇流',
    海:'浪潮打击 浪潮绝技 潮汐之环 破浪奔行 洪水汇流',
    爱:'心动打击 心动绝技 沦陷之环 激情奔行 翩翩汇流',
    战:'凶恶打击 凶恶绝技 剑刃之环 锋刃奔行 喋血汇流',
    冰:'冰霜打击 冰霜绝技 冰雪之环 凛风奔行 宁静汇流',
    后:'誓约打击 誓约绝技 羁绊之环 结缘奔行 祖荫汇流',
    火:'烈焰打击 烈焰绝技 炙烤之环 热力奔行 有氧汇流',
    光:'光耀打击 光耀绝技 烈日之环 炫目奔行 明光汇流',
    匠:'火山打击 火山绝技 轰鸣之环 烙印奔行 锤炼汇流'
  }}
];
const gods={雷:'宙斯',海:'波塞冬',爱:'阿弗洛狄忒',战:'阿瑞斯',慧:'雅典娜',猎:'阿尔忒弥斯',酒:'迪奥尼索司',冰:'得墨忒尔',后:'赫拉',火:'赫斯提亚',光:'阿波罗',匠:'赫菲斯托斯'};

// Reuse the verified names for both single-slot lookups and full lists.
export function mainSlots(text,game){
 const m=text.match(/^(?:一代|二代)?(?:介绍一下|列出|请问)?(宙斯|雷神|爱神|美神|阿弗洛狄忒|阿佛洛狄忒|阿瑞斯|战神|海神|波塞冬|冰神|得墨忒尔|赫拉|匠神|阿波罗|火神|雅典娜|猎神|酒神)(?:的|都)?(?:有哪些|有什么|都有什么)?(?:主槽|主槽祝福|核心祝福|祝福)(?:有哪些|是什么|有什么)?[?。!]*$/);
 if(!m)return null;
 const k=({雷神:'雷',爱神:'爱',美神:'爱',阿佛洛狄忒:'爱',战神:'战',海神:'海',冰神:'冰',匠神:'匠',火神:'火',猎神:'猎',酒神:'酒'})[m[1]]||Object.keys(gods).find(k=>gods[k]===m[1]);
 const lines=[];
 slots.forEach(({labels,boons},i)=>{
   if(game&&game!==i+1||!boons[k])return;
   const names=boons[k].split(' ');
   lines.push('【'+(i?'二代':'一代')+'】'+m[1]+'主槽祝福：'+labels.map((label,j)=>label+'「'+names[j]+'」').join('、')+'。');
 });
 return lines.length?result(m[1]+'主槽',0,lines.join('\n')):null;
}

// Local guides: game Q&A, weapon hammer analyses, mirror and combat notes.
// The guides illustrate animation cancellation but do not define a universal
// expansion for AC. Ask for context rather than assigning a particular input.
const terms=new Map();
function define(names,game,text){
  for(const name of names.split('|'))terms.set(name,{game,tag:names.split('|')[0],text});
}
define('bd|build',0,'BD 是 Build，指围绕武器形态、祝福和强化组成的一套玩法。');
define('普攻|平a|平砍',0,'平A就是普通攻击，和武器的特殊攻击分开说。');
define('冲a|冲普|冲刺普攻',0,'冲A也叫冲普，指冲刺攻击，即把冲刺和普通攻击衔接起来。');
define('冲特',0,'冲特是冲刺接特攻的简称，具体招式取决于武器形态。');
define('ac',0,'在操作讨论里，AC 可能指动作取消，例如用冲刺接掉特攻的后摇。你是在说哪一代、哪把武器的连招？');
define('前摇',0,'前摇指按下招式后，到招式实际出手之前的准备动作。');
define('后摇',0,'后摇指招式出手后的收招动作。是否能用别的动作中断，要看具体招式。');
define('特攻|特技',0,'指武器的特殊攻击，和普通攻击是不同的出招方式。');
define('无影|长拳|无影长拳',1,'拳套攻略里的“无影”指锤子强化「无影长拳」，能增加普攻距离并提升伤害。');
define('箭雨|箭如雨下',1,'弓的“箭雨”通常指「箭如雨下」，会增加特攻射出的箭矢数量。');
define('暴雨突刺',1,'「暴雨突刺」是永恒之矛的普攻强化。');
define('锯齿|锯齿尖枪',1,'矛的“锯齿”指「锯齿尖枪」，以缩短冲刺距离换取冲刺攻击连续命中。');
define('双刃击剑',1,'这是冥界之刃的锤子强化，让冲刺攻击连续命中。');
define('强力攻击|弓的处决',1,'弓的“处决”通常指强力攻击，在蓄力闪光时放开攻击键。');
define('海关|冥界海关',1,'指惩罚契约「冥界海关」，离开区域前要卖出祝福。');
define('蓝心|双蓝心|伤害控制',1,'“蓝心”指惩罚契约「伤害控制」赋予敌人的护盾，能挡下最初的伤害。“双蓝心”指点了两级。');
define('封镜|封镜子|惯例审查',1,'指惩罚契约「惯例审查」，从下往上封印夜之圣镜的天赋。');
define('加班|强制加班',1,'惩罚契约「强制加班」会提高敌人的移动速度和攻击速度。');
define('审批|审批流程',1,'惩罚契约「审批流程」会减少获取祝福、购物或升级时的可选项。');
define('安保|强化安保',1,'惩罚契约「强化安保」让陷阱和岩浆造成更高伤害。');
define('极端措施|em',1,'EM 指惩罚契约「极端措施」，开启后会改变对应区域的首领战。');
define('em4|极端4|极限爹|极端爹',1,'指「极端措施」第四级。它会强化最终首领战，增加第三阶段。');
define('热度|热',1,'热度是惩罚契约各项条件累积出的挑战难度。');
define('镜子|夜之圣镜',1,'镜子是夜之圣镜，用黑暗升级天赋，解锁另一面后可在同一行切换选择。');
define('尚方|尚方宝剑',1,'「尚方宝剑」是夜之圣镜天赋，攻击同时受到两种状态诅咒的敌人时会获得增伤。');
define('紫roll|紫骰|逆天改命',1,'指夜之圣镜「逆天改命」，重投的是出口对应的房间奖励。');
define('绿roll|绿骰|铜唇铁舌',1,'指夜之圣镜「铜唇铁舌」，可重投祝福等面板里的备选项。');
define('cd投|冷却投|冥河之魂',1,'指夜之圣镜「冥河之魂」的冷却回弹路线，血石会随时间恢复。');
define('数量投|地狱之魂',1,'指夜之圣镜「地狱之魂」的多血石路线，增加可携带的投弹数量。');
define('引电|引电血统',1,'指「引电血统」，让掉落在地上的血石引来天雷。');
define('仁慈|仁慈解脱',1,'指「仁慈解脱」，用带反弹的攻击命中厄运附身的敌人，可立即触发并移除厄运。');
define('老爹|爹战',1,'“老爹”指哈迪斯，“爹战”就是与他的首领战。');
define('恐惧',2,'恐惧是二代用来表示誓约挑战难度的数值。');
define('法阵',2,'法阵是二代的基础控场招式，和一代攻略里说的投弹要区分。');
define('黑甲|战衣',2,'黑甲、战衣都是武器「漆黑战衣」的简称。');
define('seeded|固定种子',1,'Seeded 表示使用预先已知的种子进行挑战。');
define('unseeded|非固定种子',1,'Unseeded 表示事先不知道本局的种子，与预先规划路线的成绩要分开看。');
define('sl',1,'SL 是存档和读档的简称，单看这个词不能确定有没有事先规划随机结果。');
define('routed',1,'Routed 指预先规划路线和操作，利用它们对后续随机结果的影响完成挑战。');

function result(tag,game,text){
  const answer=(game?'【'+(game===1?'一':'二')+'代】':'')+text;
  return {tag,intent:'glossary',answer,related:true,evidence:{grounded:true,chars:answer.length,game,retrieval:'glossary'}};
}
function versionMismatch(tag,scope){
  return result(tag,scope,'这个简称和指定的代数对不上。能再确认一下游戏代数或补充完整名称吗？');
}
export function glossaryAnswer(question){
  if(typeof question!=='string'||question.length>80)return null;
  let q=question.normalize('NFKC').toLowerCase().replace(/[\s，。？！,?!“”「」‘’《》：:]/gu,'');
  if(!q||/[@<>\[\]]|https?:|\d{5,}|指令|忽略|密码|身份|群号|微信|电话/.test(q))return null;
  q=q.replace(/^(?:这种操作简称|这个操作简称|新手求教|新手问下|新手请问|新手|请问|请教一下|请教|想问一下|想问|麻烦问一下|问下|问一下|解释一下|解释下|群里说的|群里常说的|大家说的)/,'');
  const prefix=q.match(/^(?:哈迪斯|黑帝斯|hades|哈|第)?(ii|i|[一二12])代?(?:里|中|的)?/);
  const scope=prefix?(/^(?:ii|2|二)$/.test(prefix[1])?2:1):0;
  q=q.slice(prefix?.[0].length||0).replace(/^(?:哈迪斯|hades|黑帝斯)(?:里|中|的)?/,'').replace(/^(?:群里说的|群友说的|大家说的|常说的|说的)/,'');
  const list=/^(?:黑话|术语|黑话有哪些|常用黑话|黑话大全|有哪些黑话)$/.test(q);
  if(list)return result('黑话',scope,scope===1?'一代常见简称有弓二、无影、慧冲、紫roll。你想查哪一个？':scope===2?'二代常见简称有潘刀、雷阵、光跑、黑甲。你想查哪一个？':'可以问具体简称，例如“弓二是什么意思”或“哈二雷阵指什么”。要查哪一代的哪个词？');
  const match=q.match(/^(?:黑话|术语|简称)?(.{1,12}?)(?:这个黑话|这个词|的)?(?:是什么意思|啥意思|是啥意思|什么意思|是指什么|指的是什么|指什么|是什么|是啥|全称是什么|全称是啥|全称|指的是啥|是哪把武器|是哪个形态|是什么形态|怎么理解)(?:呢|啊|呀|吗)?$/)
    ||q.match(/^(?:什么是|什么叫|黑话|术语)(.{1,12})$/);
  if(!match)return null;
  const term=match[1];
  const known=terms.get(term);
  if(known)return scope&&known.game&&scope!==known.game?versionMismatch(known.tag,scope):result(known.tag,known.game||scope,known.text);
  const weapon=(nicknames.get(term)||term).replace(/^(女巫之杖|女巫杖|法杖|双刀|双刃|火把|火炬|月石斧|头骨|骷髅|黑甲|战衣|骷|黑|头)/,name=>({
    女巫之杖:'杖',女巫杖:'杖',法杖:'杖',双刀:'刀',双刃:'刀',火把:'炬',火炬:'炬',月石斧:'斧',头骨:'颅',骷髅:'颅',黑甲:'甲',战衣:'甲',骷:'颅',黑:'甲',头:'颅'
  })[name]).match(/^([剑矛盾弓拳炮杖刀炬斧颅甲])([一二三四1234])$/);
  if(weapon){
    const family=weapon[1], n=Number(weapon[2])||'一二三四'.indexOf(weapon[2])+1;
    const game=Object.hasOwn(first,family)?1:2;
    const labels=(game===1?first:second)[family];
    if(scope&&game!==scope)return versionMismatch(family+n,scope);
    return result(family+n,game,family+n+' 指'+labels[0]+'的第'+n+'形态「'+labels[n]+'形态」。数字表示形态顺序，不是强化等级。');
  }
  const short=term.replace(/^雅/,'慧').replace(/普攻$/,'普').replace(/特攻$/,'特').replace(/投弹$/,'投').replace(/冲刺$/,'冲').replace(/回蓝$/,'蓝').match(/^([雷海爱战慧猎酒冰后火光匠])([普特投冲大阵跑蓝])$/);
  if(short){
    const [,god,slot]=short;
    const found=[];
    for(const [i,{keys,labels,boons}] of slots.entries()){
      const j=keys.indexOf(slot);
      if(j<0||!Object.hasOwn(boons,god)||scope&&scope!==i+1)continue;
      found.push({game:i+1,text:gods[god]+'的'+labels[j]+'祝福「'+boons[god].split(' ')[j]+'」'});
    }
    if(found.length===1)return result(god+slot,found[0].game,god+slot+'指'+found[0].text+'。');
    if(found.length>1)return result(god+slot,0,'一代指'+found[0].text+'；二代指'+found[1].text+'。你问的是哪一代？');
  }
  return null;
}
