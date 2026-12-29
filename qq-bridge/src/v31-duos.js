// Left: EA guide index and independently identifiable god pair.
// Right: same pair in Hades II Scripts/TraitData_Duo.lua. Neither effect
// equivalence nor a direct rename is inferred. Single-owner EA names and
// ambiguous pairings are deliberately excluded.
const legacy=new Map([
  ['灭世风暴',['宙斯与得墨忒耳','冰雹风暴']], // 95, RootStrikeBoon 793
  ['送终之火',['赫拉与赫斯提亚','炽烈光环']], // 104, ManaRestoreDamageBoon 1233
  ['自力更生',['赫拉与赫菲斯托斯','刚强勇毅']], // 105, ManaShieldBoon 846
  ['灵魂伴侣',['赫拉与阿佛洛狄忒','神魂颠倒']], // 107, CharmCrowdBoon 101
  ['黄金法则',['赫拉与波塞冬','涟漪效应']], // 108, MoneyDamageBoon 940
  ['撼地重锤',['波塞冬与赫菲斯托斯','震天动地']], // 115, MassiveCastBoon 898
  ['晴空骤雨',['阿波罗与得墨忒耳','热带气旋']], // 120, StormSpawnBoon 245
  ['室内温度',['得墨忒耳与赫菲斯托斯','碎冰重击']], // 121, ClearRootBoon 632
  ['凤凰涅槃',['阿波罗与赫斯提亚','暖风拂面']], // 129, CoverRegenerationBoon 410
  ['耀眼轰击',['阿波罗与赫菲斯托斯','醒脑重锤']], // 131, BlindClearBoon 335
  ['轻柔爱抚',['阿佛洛狄忒与赫菲斯托斯','心之律动']], // 134, SlamManaBurstBoon 54
  ['链式反应',['赫菲斯托斯与赫斯提亚','趁热打铁']] // 138, DoubleMassiveAttackBoon 879
]);
const current=new Set([
  ...[...legacy.values()].map(([,name])=>name),
  '天雷地火','湍流激电','电流主宰','浪漫火花','弃后保王','家传珍宝','弃暗投明','弃王保后',
  '度假胜地','自然选择','海滩飞球','灼人蒸汽','蚀骨冰焰','辉耀天灾','阳光心态','燃烧欲望'
]);

export function modernDuo(question,proof){
  if(typeof proof?.exact!=='function'||typeof question!=='string'||question.length>90)return null;
  const text=question.normalize('NFKC').toLowerCase().replace(/[\s「」《》“”!?,。:]/gu,'');
  if(!/(?:哈迪斯|黑帝斯|哈|hades)(?:二|2|ii)|(?:第)?[二2]代/.test(text))return null;
  if(/(?:哈迪斯|黑帝斯|哈|hades)(?:一|1|i(?!i))|[一1]代|只看旧版|仅查旧版|当时|原来|以前|历史版本|抢先体验|ea版/.test(text))return null;
  const body=text.replace(/(?:哈迪斯|黑帝斯|哈|hades)(?:二|2|ii)(?:代)?|(?:第)?[二2]代/,'')
    .replace(/^(?:请问|请教|请|帮我|查一下|查下|查资料|查群文件|查|资料|群文件|图鉴|旧图鉴|旧版图鉴|正式版|当前版本|现在|里的|里|中|的|双重祝福|双重){0,9}/,'')
    .replace(/(?:查资料|查群文件|帮我查一下|帮我查)$/,'');
  const match=body.match(/^([一-龥]{4})(?:的)?(?:双重祝福|双重|祝福)?(?:的)?(?:前置(?:条件)?(?:是什么|有哪些|是啥|怎么凑|需要什么)?|怎么出|怎么拿|怎么凑|怎么触发|如何触发|如何获得|需要哪些前置|要什么前置|解锁条件)(?:呢|啊|呀|吗)?$/);
  if(!match)return null;
  const name=match[1],old=legacy.get(name);
  if(!old&&!current.has(name))return null;
  const modern=old?.[1]||name;
  const exact=proof.exact('哈2'+modern+'双重祝福前置是什么');
  if(exact?.gateConflict)return {...exact,legacyName:old?name:undefined};
  if(!exact?.answer||exact.intent!=='duo'||exact.evidence?.grounded!==true||exact.evidence.game!==2||
     !exact.answer.includes('「'+modern+'」'))return null;
  const note=old?'哈2当前祝福表未找到旧名「'+name+'」。同属'+old[0]+'的现行双重是「'+modern+'」，仅按神祇组合对应，不能据此认定为同效果改名。\n':'';
  const answer=note+exact.answer;
  return {...exact,tag:modern,legacyName:old?name:undefined,intent:'verified',related:true,answer,
    evidence:{...exact.evidence,chars:answer.length,intent:'duo'}};
}
