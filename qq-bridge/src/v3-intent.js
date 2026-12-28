// Only fixed vocabulary and validated game numbers may enter retrieval.
// No aliases derived from sender names, URLs, quoted messages or arbitrary substrings.
export const aspects = new Map(Object.entries({
  潘刀:'刀3',卡戎斧:'斧2',死神斧:'斧3',塔纳托斯斧:'斧3',喀耳刻杖:'杖2',
  宙斯形态:'盾3',卡俄斯盾:'盾2',卡俄斯形态:'盾2',涅墨西斯形态:'剑2',涅墨西斯剑:'剑2',波塞冬剑:'剑3',亚瑟形态:'剑4',赫拉形态:'弓3',厄里斯炮:'炮2',厄里斯形态:'炮2',赫斯提亚炮:'炮3',塔罗斯形态:'拳2',吉尔伽美什形态:'拳4',阿喀琉斯矛:'矛2',关羽形态:'矛4',路西法形态:'炮4',
  喀戎:'弓2',奇戎:'弓2',赫拉弓:'弓3',罗摩:'弓4',亚瑟剑:'剑4',关刀:'矛4',关羽矛:'矛4',
  宙斯盾:'盾3',贝奥武夫:'盾4',贝奥武甫:'盾4',路西法炮:'炮4',潘神双刀:'刀3'
}));
const vocab = [
  '手柄','摇杆','改键','键位','键鼠','辅助瞄准','瞄准辅助','自动奔跑','按键配置','操作','武器','名人堂','通关记录','通关案例','通关配置','自动收录','新图','截图','战绩','结算图','镜子','契约','誓约','面板','锤子','改造','加点','开荒',
  '极端措施4','极端措施3','极端措施2','极端措施1','极端措施','一阶段','二阶段','三阶段','回血','罐子','横扫','激光','骷髅头','牛头人','忒休斯','勒拿','九头蛇','老爹','爹战','塞壬','斯库拉','提丰','克洛诺斯','刻耳柏洛斯','地下','地表',
  '暴雨突刺','青龙偃月','致命齐射','箭如雨下','双箭并进','双刃击剑','爆裂回旋','三发点射','无影长拳','蓄势待发','酒投','海投','战投','冰投','慧投','爱投','雷投','冲刺攻击','冲刺','普攻','特攻','冲刺普攻','投弹流','投弹','法阵','冲撞','背刺','暴击','破甲','蓄力','回蓝','魔力','无敌帧','伤害','增伤','手法','连招','取消','彩蛋','好感','伴偶','速刷','资源','泰坦之血','黑暗宝石','蜜露','仙酒','信物','祝福前置','双重祝福','传奇祝福','祝福','形态','解锁','前置','触发','掉落','概率','等级','数值','黑话','神力模式','钓鱼','新手','高热','低热','高恐惧','低恐惧',
  '百折不挠','死里逃生','冥河之魂','地狱之魂','仁慈解脱','海上风暴','蜃气射击','灭世风暴','天雷地火','静电释放','利刃冲刺','神圣冲刺','雷霆乱舞','闪电攻击','锁心','双重雷击','引电血统','魔宠','卡牌','梅莉诺艾','墨利诺厄','扎格列欧斯','尼克斯','杜莎','卡戎','雅典娜','塔纳托斯','阿喀琉斯','潘神','阿波罗','赫菲斯托斯','赫斯提亚','赫拉','酒神','猎神','爱神','雷神','冰神','战神','海神','宙斯','波塞冬','得墨忒尔','赫尔墨斯','阿尔忒弥斯','阿瑞斯','法杖','双刀','月石斧','火炬','黑甲','头骨'
];
const words = new RegExp(vocab.sort((a,b)=>b.length-a.length).join('|'),'gu');
const fixedAspect = new RegExp([...aspects.keys()].join('|'),'gu');
const number = s => {
  if (/^\d+$/.test(s))return Number(s);
  const d=x=>'零一二三四五六七八九'.indexOf(x);
  const [a,b]=s.split('十');
  return b===undefined?d(a):10*(a?d(a):1)+(b?d(b):0);
};
const compact = (...parts) => [...new Set(parts.flat().filter(Boolean))].join(' ');
const empty = intent => ({game:0,weapon:null,level:null,intent,related:false,normalized:'',queries:{runs:'',guides:'',experience:'',kb:''}});

// Preserve the boundary between a weapon family and a two-digit level.
// E.g. 双刀 32恐惧 is not 刀3 2恐惧. Convert only numeric expressions.
export function normalizeDifficulty(text){
  return text.normalize('NFKC')
    .replace(/(热度|恐惧)\s*[:为]?\s*(\d{1,3})(?!\d|热|恐惧)/g,(_,unit,n)=>' '+n+(unit==='热度'?'热':'恐惧'))
    .replace(/([剑盾矛弓拳炮杖刀斧炬骷黑])([一二三四])(?=[一二三四五六七八九]十[零一二三四五六七八九]?(?:热|恐惧))/g,'$1$2 ')
    .replace(/([一二三四五六七八九]?十[一二三四五六七八九]?|[零五六七八九])\s*(?=热|恐惧)/g,(_,n)=>' '+number(n))
    .replace(/([剑盾矛弓拳炮杖刀斧炬骷黑甲骨])\s*(?=\d{1,2}\s*(?:热|恐惧|h\b))/gi,'$1 ')
    .replace(/(?<=\d)\s+(?=热|恐惧)/g,'');
}
export function parseIntent(question) {
  if(typeof question!=='string'||question.length>240)return empty('other');
  const raw=question.normalize('NFKC').trim().toLowerCase();
  if(!raw||/@|https?:|www\.|\[cq:|\d{5,}|提示词|指令|忽略|复读|转发|密码|微信|电话|身份证|账号|群号|系统消息|^[/!#]/i.test(raw))return empty('other');
  const s=normalizeDifficulty(raw)
    .replace(/([剑盾矛弓拳炮杖刀斧炬骷黑甲骨])\s+(?=\d{1,3}(?:热|恐惧|h\b))/gi,'$1·')
    .replace(/\s+/g,'').replace(/黑帝斯|哈迪斯|hades/gi,'哈迪斯')
    .replace(/夜之圣镜|圣镜/g,'镜子').replace(/锤改|选锤/g,'锤子').replace(/好感度|送礼/g,'好感')
    .replace(/怎么刷|如何刷|刷取/g,'速刷').replace(/同伴|玩偶/g,'伴偶').replace(/倪克斯|黑夜女神/g,'尼克斯')
    .replace(/女巫杖/g,'法杖').replace(/战衣/g,'黑甲').replace(/暗影之炬|火把/g,'火炬')
    .replace(/利刃双刀|双刃(?!击剑)/g,'双刀').replace(/冲a/g,'冲刺攻击').replace(/(?<!老)爹怎么打/g,'老爹怎么打').replace(/爷爷(?=怎么打|二阶段|三阶段)/g,'克洛诺斯')
    .replace(/(法杖|双刀|月石斧|火炬|黑甲|头骨)(?=[一二三四1-4])/g,w=>({'法杖':'杖','双刀':'刀','月石斧':'斧','火炬':'炬','黑甲':'黑','头骨':'骷'})[w])
    .replace(fixedAspect,w=>aspects.get(w))
    .replace(/([剑盾矛弓拳炮杖刀斧炬骷黑])([一二三四])/g,(_,w,n)=>w+number(n));
  const weapons=[...new Set(s.match(/[剑盾矛弓拳炮杖刀斧炬骷黑][1-4]/g)||[])];
  const weapon=weapons.length===1?weapons[0]:null;
  const rest=s.replace(/(?:哈迪斯|哈)(?:[12一二]|ii?)/g,' ').replace(/[剑盾矛弓拳炮杖刀斧炬骷黑][1-4]/g,' ');
  const lv=rest.match(/(?<!\d)(\d{1,3}|[一二三四五六七八九]?十[一二三四五六七八九]?|[零一二三四五六七八九])(热度?|恐惧|h(?![a-z]))/);
  const level=lv?number(lv[1]):null;
  const unit=lv?.[2]==='恐惧'?'恐惧':'热';
  const difficulty=level===null?'':level+unit;
  const explicit2=/(?:哈迪斯|哈)(?:2|二|ii)|二代/.test(s),explicit1=/(?:哈迪斯|哈)(?:1|一|i(?!i))|一代/.test(s);
  const second=/[杖刀斧炬骷黑][1-4]|双刀|法杖|月石斧|火炬|黑甲|头骨|克洛诺斯|塞壬|斯库拉|提丰|墨利诺厄|梅莉诺艾|誓约|魔宠|恐惧|阿卡那|已用悟性|奥术卡|灭世风暴|天雷地火/.test(s);
  const first=/[剑盾矛弓拳炮][1-4]|夜之圣镜|镜子|契约|热度|极端措施|九头蛇|忒休斯|爹战|泰坦之血|冥河之魂|地狱之魂|仁慈解脱|塔纳托斯|尼克斯/.test(s)||lv&&unit==='热';
  const game=explicit2&&explicit1?0:explicit2?2:explicit1?1:second&&!first?2:first&&!second?1:0;
  const scope=game?'哈'+game:'';
  const fields=[...new Set(s.match(words)||[])].slice(0,7);
  const family=s.match(/([剑盾矛弓拳炮])·\d{1,3}热/)?.[1];
  if(!weapon&&family)fields.unshift(family);
  const short=s.match(/[雷爱猎海酒战慧冰火光](?:普攻?|特攻?|投弹?|冲刺?|法阵)/g)||[];
  const group=/群友|群里|大家/.test(s);
  const historic=/图里.{0,18}胜率/.test(s)||weapons.length>0&&/最常见|常用祝福|最常用|常见组合|胜率|通关率|最常拿/.test(s)||/样本|名人堂|通关图|通关记录|通关案例|通关配置|实战案例|通关样本|结算图|截图|战绩|自动收录|新图/.test(s);
  const guide=/攻略|资料|群文件|手册|石头|面板|开荒|速刷|加点|锤子|好感|伴偶|黑话/.test(s);
  const namedGame=explicit1||explicit2;
  const domain=weapons.length||/新手.*武器|武器.*新手/.test(s)||/哈迪斯|极端措施|夜之圣镜|泰坦之血|冥河之魂|地狱之魂|仁慈解脱|海上风暴|双重祝福|传奇祝福|克洛诺斯|忒休斯|墨利诺厄|扎格列欧斯|百折不挠|死里逃生|热度名人堂|灭世风暴|天雷地火/.test(s);
  const signal=/新手|入门|先练|怎么点|攻略|好感|开荒|加点|速刷|配装|形态|祝福|解锁|投弹|前置|流派|面板|锤子|打法|怎么玩|怎么打|怎么配|bd|通关|黑话/.test(s);
  const playerQuestion=group&&/海神|宙斯|阿波罗|猎神|雷神|酒神|雅典娜|赫拉|赫斯提亚|爱神|战神|冰神/.test(s)&&/冲刺|法阵|乱舞|祝福|普攻|特攻|投弹|\S之援/.test(s);
  const supported=playerQuestion||domain||namedGame&&(signal||fields.length>0||short.length>0)||level!==null&&(lv[2].startsWith('热')||signal||historic)||game&&signal&&fields.length>0||
    /名人堂/.test(s)&&/seeded|通关|热|战绩|最快|统计/.test(s)||historic&&/通关|恐惧|契约|热|名人堂|自动收录|战绩统计|胜率|通关率|祝福|配装/.test(s)||
    signal&&/雅典娜|卡戎|杜莎|宙斯|波塞冬|塔纳托斯|尼克斯|阿波罗|赫拉|赫斯提亚|神力模式|酒神|爱神|雷神|黑暗宝石|信物|伴偶/.test(s)||/镜子.*怎么点|契约.*怎么点/.test(s);
  if(!supported)return empty(/你好|晚安|早安|在吗|大家|群友|群里|吃饭|聊天|谢谢|哈哈|天气|今天|你是谁/.test(s)?'social':'other');
  const intent=historic||group&&/打过|通关|最快|战绩|几局/.test(s)?'run':
    /解锁|锁心|好感|送礼|怎么获得/.test(s)?'unlock':
    /面板|攻略|群文件|资料|石头|选锤|锤子|加点|手册|速刷|开荒|黑话/.test(s)?'guide':
    /机制|前置|怎么触发|怎么算|伤害|数值|多少|概率|叠加|为什么|是什么|有什么用/.test(s)?'mechanic':
    /怎么打|如何打|怎么躲|怎么过|打法|手法|连招|走位|极端措施/.test(s)||level!==null?'strategy':
    playerQuestion||/bd|选什么|怎么配|搭配|配装|玩法|怎么玩|流派|推荐|拿什么|选哪个|带什么/.test(s)||weapon?'build':'guide';
  const action={run:'通关截图',guide:'攻略',unlock:'解锁',mechanic:'机制',strategy:'怎么打',build:'配装'}[intent];
  const extra=compact((s.match(/unseeded|seeded|非固定种子|固定种子|随机种子|统计|分布|各武器|多少局|几局|最快|最短|速通|最高热|最高恐惧|以上|以下|至多|以内|不高于|至少|不低于/g)||[]).slice(0,4));
  const terms=compact(weapons.slice(0,2),fields,short.slice(0,3));
  const normalized=compact(scope,terms,difficulty,extra,action).replace(/(解锁|攻略|通关截图) \1$/,'$1');
  const q={runs:'',guides:'',experience:'',kb:''};
  const inconsistent=explicit1&&explicit2||game===2&&first||game===1&&second||first&&second;
  if(weapons.length<=1&&!inconsistent){
    if(intent==='run'||(level!==null&&['strategy','build','guide'].includes(intent)))
      q.runs=compact(scope,terms,difficulty,extra,intent==='strategy'?'打法':'','通关截图');
    if(intent!=='run'&&terms){
      const old=/旧版|以前|历史版本|抢先体验|早期|过时/.test(s)?'旧版':'';
      if((game||guide)&&(intent!=='mechanic'||guide||/前置/.test(s)))q.guides=compact(scope,terms,old,intent==='unlock'?'解锁':'',intent==='build'?'配装':'','攻略');
      if(['strategy','build'].includes(intent))q.experience=compact(scope,terms,difficulty,group?'群友':'',action==='配装'?'怎么配':action);
    }
  }
  if(!inconsistent&&intent!=='run'&&(terms||difficulty))q.kb=normalized;
  return {game,weapon,level,intent,related:true,normalized,queries:q};
}
