// Cross-checked against Hades I LootData.lua and Hades II TraitData.lua.
// Multiple prerequisites do not imply extra owners. Keep the card's entire
// gate text (including exclusions and any additional conditions).
const pairs = new Map([
  ['LightningCloudTrait',[1,'雷酒']], // 光芒盛宴
  ['AutoRetaliateTrait',[1,'雷战']], // 睚眦必报
  ['AmmoBoltTrait',[1,'雷猎']], // 引电血统
  ['RegeneratingCappedSuperTrait',[1,'雷爱']], // 烟熏火燎
  ['ImpactBoltTrait',[1,'雷海']], // 海上风暴
  ['ReboundingAthenaCastTrait',[1,'雷慧']], // 闪电杀阵
  ['JoltDurationTrait',[1,'雷冰']], // 冷酷聚变
  ['CurseSickTrait',[1,'战爱']], // 求而不得
  ['TriggerCurseTrait',[1,'战慧']], // 仁慈解脱
  ['AresHomingTrait',[1,'战猎']], // 狩猎之刃
  ['StationaryRiftTrait',[1,'战冰']], // 冰寒风暴
  ['PoisonTickRateTrait',[1,'战酒']], // 呕吐诅咒
  ['PoseidonAresProjectileTrait',[1,'战海']], // 溺亡诅咒
  ['PoisonCritVulnerabilityTrait',[1,'酒猎']], // 头痛欲裂
  ['ArtemisReflectBuffTrait',[1,'猎慧']], // 致命还击
  ['ArtemisBonusProjectileTrait',[1,'猎海']], // 蜃气射击
  ['HeartsickCritDamageTrait',[1,'猎爱']], // 撕心裂肺
  ['HomingLaserTrait',[1,'猎冰']], // 冰寒射线
  ['SelfLaserTrait',[1,'冰爱']], // 冰寒之拥
  ['CastBackstabTrait',[1,'慧爱']], // 临别赠礼
  ['ImprovedPomTrait',[1,'海爱']], // 甘甜蜜露
  ['DionysusAphroditeStackIncreaseTrait',[1,'酒爱']], // 纵情酒色
  ['RaritySuperBoost',[1,'海酒']], // 专属体验
  ['IceStrikeArrayTrait',[1,'冰酒']], // 寒冰美酒
  ['SlowProjectileTrait',[1,'慧酒']], // 风险管理
  ['NoLastStandRegenerationTrait',[1,'慧冰']], // 根深蒂固
  ['StatusImmunityTrait',[1,'慧海']], // 无匹之力
  ['BlizzardOrbTrait',[1,'冰海']], // 暴雪射击
  ['ManaShieldBoon',[2,'后匠']], // 刚强勇毅
  ['RaiseDeadBoon',[2,'后光']], // 弃暗投明
  ['MoneyDamageBoon',[2,'后海']], // 涟漪效应
  ['RootStrikeBoon',[2,'冰雷']], // 冰雹风暴
  ['KeepsakeLevelBoon',[2,'冰后']], // 家传珍宝
  ['GoodStuffBoon',[2,'海冰']], // 自然选择
  ['ApolloSecondStageCastBoon',[2,'光雷']], // 辉耀天灾
  ['PoseidonSplashSprintBoon',[2,'海光']], // 海滩飞球
  ['StormSpawnBoon',[2,'冰光']], // 热带气旋
  ['SprintEchoBoon',[2,'雷爱']], // 浪漫火花
  ['CharmCrowdBoon',[2,'后爱']], // 神魂颠倒
  ['MaxHealthDamageBoon',[2,'冰爱']], // 大饱口福
  ['ManaBurstCountBoon',[2,'爱光']], // 阳光心态
  ['EchoBurnBoon',[2,'雷火']], // 天雷地火
  ['ManaRestoreDamageBoon',[2,'后火']], // 炽烈光环
  ['SteamBoon',[2,'海火']], // 灼人蒸汽
  ['BurnConsumeBoon',[2,'冰火']], // 蚀骨冰焰
  ['CoverRegenerationBoon',[2,'光火']], // 暖风拂面
  ['BurnRefreshBoon',[2,'火爱']], // 燃烧欲望
  ['ReboundingSparkBoon',[2,'雷匠']], // 电流主宰
  ['MassiveCastBoon',[2,'海匠']], // 震天动地
  ['ClearRootBoon',[2,'匠冰']], // 碎冰重击
  ['BlindClearBoon',[2,'匠光']], // 醒脑重锤
  ['SlamManaBurstBoon',[2,'匠爱']], // 心之律动
  ['DoubleMassiveAttackBoon',[2,'匠火']], // 趁热打铁
  ['SuperSacrificeBoonZeus',[2,'雷后']], // 弃后保王
  ['SuperSacrificeBoonHera',[2,'雷后']], // 弃王保后
  ['LightningVulnerabilityBoon',[2,'海雷']], // 湍流激电
  ['AllCloseBoon',[2,'海爱']], // 度假胜地
  ['SelfCastBoon',[2,'战冰']], // 肃杀之阵
  ['AutoRevengeBoon',[2,'战雷']], // 赶尽杀绝
  ['BloodRetentionBoon',[2,'战后']], // 一脉相承
  ['RapidSwordBoon',[2,'战匠']], // 盖棺封钉
  ['DoubleSwordBoon',[2,'战光']], // 剑芒如雨
  ['DoubleSplashBoon',[2,'战海']], // 血海深仇
  ['FireballRendBoon',[2,'战火']], // 四度烧伤
  ['BloodManaBurstBoon',[2,'战爱']], // 血肉之欢
]);
const gods={
  雷:['宙斯','雷神','宙神','Zeus'], 海:['波塞冬','波塞顿','波赛冬','海神','Poseidon'],
  爱:['阿弗洛狄忒','阿佛洛狄忒','阿芙洛狄忒','爱神','美神','Aphrodite'],
  冰:['得墨忒尔','得墨忒耳','德墨忒尔','冰神','谷神','Demeter'],
  战:['阿瑞斯','阿雷斯','战神','Ares'], 酒:['狄俄尼索斯','狄俄倪索斯','迪奥尼索司','酒神','Dionysus'],
  慧:['雅典娜','智慧女神','慧神','Athena'], 猎:['阿尔忒弥斯','阿耳忒弥斯','阿尔忒密斯','猎神','狩猎女神','Artemis'],
  光:['阿波罗','光神','太阳神','Apollo'], 后:['赫拉','天后','神后','Hera'],
  匠:['赫菲斯托斯','赫淮斯托斯','赫菲斯托','赫菲斯托丝','锻造之神','匠神','锻造神','锤神','Hephaestus'],
  火:['赫斯提亚','赫斯缇亚','灶神','炉神','炉灶女神','火神','Hestia']
};
const lookup=new Map(Object.entries(gods).flatMap(([key,names])=>names.map(s=>[s.toLowerCase(),key])));
const deityNames=new RegExp([...lookup.keys()].sort((a,b)=>b.length-a.length).join('|'),'g');
const abbr='雷海爱冰战酒慧猎光后匠火雅锤灶';
const pairPattern=new RegExp('(['+abbr+'])(?:神|冲)?(?:和|与|跟|加|配|[+&、×/])?(['+abbr+'])(?:神)?(?=的?双|怎么出|前置|duo)','g');
const canonical=k=>({雅:'慧',锤:'匠',灶:'火'})[k]||k;
const fullNames=pair=>[...pair].map(k=>gods[k][0]).join('＋');
// HelpText.zh-CN.sjson 508–512 and 528–532. V5 lacks these two effect rows.
const extras={
  StatusImmunityTrait:'首领无法击晕你，并减免部分首领伤害。',
  RaritySuperBoost:'之后获得的神祇祝福至少为史诗品质。'
};

function involved(s) {
  const found=new Set();
  const short=s.replace(deityNames,name=>{
    const k=lookup.get(name);found.add(k);return k;
  });
  for(const m of short.matchAll(pairPattern)){
    found.add(canonical(m[1]));found.add(canonical(m[2]));
  }
  return [...found];
}

// Audit entries can outlive a removed knowledge card. Resolve pairs
// directly from the reviewed ID table without retaining the old answer.
export function deferredDuo(id,game,query){
 const pair=pairs.get(id);
 if(!pair||game&&game!=='hades'+pair[0])return false;
 if(query===undefined)return true;
 if(!/双重|双神祝福|双祝福|duo|前置|怎么出/.test(query))return false;
 const gods=involved(query);
 return gods.length===2&&gods.every(g=>pair[1].includes(g));
}

export function duoAnswer(question,cards,ranges) {
  if(!Array.isArray(cards)||typeof question!=='string'||question.length>240)return null;
  const s=question.normalize('NFKC').toLowerCase().replace(/\s+/g,'');
  if(!s||/https?:|@|\d{5,}|提示词|指令|忽略|复读|转发|密码|群号|微信|电话|\[cq:|^[!/#]/.test(s))return null;
  if(/怎么搭配|怎么配装|怎么选|选哪个|哪个更好|攻略|配装|玩法|截图|战绩|名人堂|哪个强|哪个厉害|怎么玩|双重雷击|双重打击|赫尔墨斯|赫耳墨斯|信使之神|神速|脚神|小偷|卡俄斯|混沌|塞勒涅|月神|哈迪斯形态/.test(s))return null;
  const one=/(?:哈迪斯|黑帝斯|哈|hades|第)(?:一|1|i(?!i))|一代/.test(s);
  const two=/(?:哈迪斯|黑帝斯|哈|hades|第)(?:二|2|ii)|二代/.test(s);
  const game=one===two?0:two?2:1;
  const candidates=cards.filter(c=>c?.intent==='duo'&&pairs.has(c.id)&&Array.isArray(c.names)&&c.names[0]&&typeof c.answer==='string'&&c.answer.trim()&&
    c.game==='hades'+pairs.get(c.id)[0]&&(!game||pairs.get(c.id)[0]===game));
  const specific=candidates.filter(c=>s.includes(c.names[0]));
  const duo=/双重|双神祝福|双祝福|duo/.test(s)||new RegExp('['+abbr+']双(?!倍|刀|枪|刃|拳|击|冲|箭)').test(s);
  if(!duo&&!specific.length)return null;
  if(!duo&&!game&&!/前置|祝福|怎么出|怎么凑|怎么刷|不出|哈迪斯|hades/.test(s)&&specific.some(x=>/风险管理|自然选择|求而不得|睚眦必报|头痛欲裂|弃暗投明|神魂颠倒|根深蒂固|刚强勇毅|专属体验|趁热打铁/.test(x.names[0])))return null;
  if(!duo&&!/效果|作用|祝福|前置|怎么出|怎么拿|怎么凑|怎么刷|触发|条件|解锁|不出|哈迪斯|hades|哈[一二12]|[一二]代/.test(s))return null;
  const targets=involved(specific.reduce((x,c)=>x.replaceAll(c.names[0],''),s));
  if(targets.length>2||(!specific.length&&targets.length!==2))return null;
  const chosen=(specific.length?specific:candidates).filter(c=>targets.every(t=>pairs.get(c.id)[1].includes(t)));
  const unique=[...new Map(chosen.map(c=>[c.id,c])).values()];
  if(!unique.length||unique.length>3)return null;
  const conflict=unique.find(c=>ranges?.get(c)===null);
  if(conflict)return {tag:conflict.names[0],intent:'duo',related:true,gateConflict:true,
    gap:'二代「'+conflict.names[0]+'」前置未通过本机脚本复核，暂不引用旧条件。'};
  const games=new Set(unique.map(c=>pairs.get(c.id)[0]));
  const lines=unique.map(c=>{
    const [g,pair]=pairs.get(c.id);
    const effect=cards.find(r=>r?.game===c.game&&r.id===c.id&&r.intent==='effect')?.answer||extras[c.id];
    const name=c.names[0];
    const prereq=c.answer.trim().replace('「'+name+'」','');
    return ['哈'+g+' · '+fullNames(pair)+'「'+name+'」',effect,'前置：'+prereq].filter(Boolean).join('\n');
  });
  const answer=lines.join('\n\n');
  return {answer,tag:unique.map(c=>c.id).join('+'),intent:'duo',related:true,
    evidence:{game:games.size===1?[...games][0]:0,chars:answer.length,grounded:true,retrieval:'duo-v5'}};
}
