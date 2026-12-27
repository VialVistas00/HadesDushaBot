// 一代机制按本机 hades-kb/raw/hades1 快照整理。refs 中的行号从 1 开始，
// 对应 Game/Text/zh-CN/HelpText.zh-CN.sjson 和 Scripts 下的 Lua 文件。
// 形态顺序取 WeaponUpgradeData.lua；tip 是操作建议，不能当作游戏原文或固定效果。
export const aspects1 = {
  '剑1': {
    name: '扎格列欧斯形态', weapon: '冥界之刃',
    mechanic: '升级后普攻出招更快，移动速度也会提高。',
    tip: '从敌人侧面贴近，砍几下就移动到背后，别为了打满连段一直站在正面。',
    refs: ['WeaponUpgradeData.lua:14','HelpText.zh-CN.sjson:2815','TraitData.lua:38299']
  },
  '剑2': {
    name: '涅墨西斯形态', weapon: '冥界之刃',
    mechanic: '使用特攻后，接下来 3 秒内的普攻获得额外暴击几率。',
    tip: '先用特攻开暴击窗口，再接冲刺普攻追着打。等敌人进入攻击距离再开窗口。',
    refs: ['WeaponUpgradeData.lua:21','HelpText.zh-CN.sjson:2830','TraitData.lua:20318']
  },
  '剑3': {
    name: '波塞冬形态', weapon: '冥界之刃',
    mechanic: '特攻命中敌人能震落嵌在其身上的血石。升级形态还能提高投弹伤害。',
    tip: '用能嵌入敌人的投弹先手，再近身特攻取回血石，捡起后重新投弹。',
    refs: ['WeaponUpgradeData.lua:31','HelpText.zh-CN.sjson:2845','TraitData.lua:38625']
  },
  '剑4': {
    name: '亚瑟形态', weapon: '冥界之刃',
    mechanic: '生命上限增加 50，普攻改为重斩。特攻生成持续 7 秒的神圣结界，在其中可减伤并减缓敌人行动。',
    tip: '先把结界放在准备交战的位置，利用减速留出的空当挥剑。敌人移出结界时及时换位。',
    refs: ['WeaponUpgradeData.lua:45','HelpText.zh-CN.sjson:2860','HelpText.zh-CN.sjson:4140','HelpText.zh-CN.sjson:4145','TraitData.lua:21146']
  },
  '矛1': {
    name: '扎格列欧斯形态', weapon: '永恒之矛',
    mechanic: '升级会强化特攻投枪和收枪两段，增加伤害、射程与飞行速度。',
    tip: '投枪后调整站位，让敌人处在矛尖和自己之间再收枪，争取让回程也命中。',
    refs: ['WeaponUpgradeData.lua:60','HelpText.zh-CN.sjson:2880','TraitData.lua:38466','TraitData.lua:38479','TraitData.lua:38487']
  },
  '矛2': {
    name: '阿喀琉斯形态', weapon: '永恒之矛',
    mechanic: '特攻投枪后再按特攻，可冲向矛并伤害沿途敌人。冲锋陷阵后，接下来共 4 次普攻或投弹获得增伤。',
    tip: '先看好矛的落点再冲过去。想把增伤留给投弹，就在冲锋后先投弹，别急着平刺。',
    refs: ['WeaponUpgradeData.lua:67','HelpText.zh-CN.sjson:2895','HelpText.zh-CN.sjson:4100','HelpText.zh-CN.sjson:8284','TraitData.lua:42030']
  },
  '矛3': {
    name: '哈迪斯形态', weapon: '永恒之矛',
    mechanic: '蓄力横扫变成范围更大的神罚攻击。被扫中的敌人短时间内会受到更高的普攻和特攻伤害。',
    tip: '趁敌人靠近前蓄力，一扫命中多只后，再用平刺或投枪集火威胁最大的目标。',
    refs: ['WeaponUpgradeData.lua:78','HelpText.zh-CN.sjson:2910','HelpText.zh-CN.sjson:4105','TraitData.lua:41870']
  },
  '矛4': {
    name: '关羽形态', weapon: '永恒之矛',
    mechanic: '生命上限和回复量降低。普攻变重，特攻掷出爆裂飞矛，蓄力横扫放出的旋转刀刃命中可回血。',
    tip: '先找安全距离放旋刃，瞄准成群的敌人争取多次命中。来不及蓄力时改用远程特攻。',
    refs: ['WeaponUpgradeData.lua:88','HelpText.zh-CN.sjson:2925','HelpText.zh-CN.sjson:4130','HelpText.zh-CN.sjson:4135','TraitData.lua:28466']
  },
  '盾1': {
    name: '扎格列欧斯形态', weapon: '混沌之盾',
    mechanic: '升级增加普攻和冲刺攻击的基础伤害。',
    tip: '想利用形态的加伤，可以用冲刺攻击接近，再接盾击。遇到连续弹幕时长按普攻防御。',
    refs: ['WeaponUpgradeData.lua:205','HelpText.zh-CN.sjson:2945','HelpText.zh-CN.sjson:8308','TraitData.lua:38540']
  },
  '盾2': {
    name: '卡俄斯形态', weapon: '混沌之盾',
    mechanic: '完成奔牛冲撞后，下一次特攻会额外掷出盾牌。升级增加额外投盾数量。',
    tip: '先举盾挡住正面攻击，再冲到敌群边缘投盾。想再次多投，就先补一次奔牛冲撞。',
    refs: ['WeaponUpgradeData.lua:211','HelpText.zh-CN.sjson:2975','HelpText.zh-CN.sjson:8320','TraitData.lua:23503']
  },
  '盾3': {
    name: '宙斯形态', weapon: '混沌之盾',
    mechanic: '特攻放出风暴之盾，持续打击周围敌人。飞盾在外时仍可普攻，再按特攻可以召回。',
    tip: '让飞盾留在敌人身边，自己用盾击补伤害。目标离开飞盾范围后，调整站位再召回。',
    refs: ['WeaponUpgradeData.lua:221','HelpText.zh-CN.sjson:2960','HelpText.zh-CN.sjson:4110','HelpText.zh-CN.sjson:8316','TraitData.lua:25985']
  },
  '盾4': {
    name: '贝奥武夫形态', weapon: '混沌之盾',
    mechanic: '自身承受的伤害提高 10%。投弹键把血石装入盾中，巨龙怒袭结束时一并释放；升级提高怒袭伤害和范围。',
    tip: '先装填血石，再长按普攻蓄力冲撞。让冲撞终点落在目标附近，避免把投弹留在身后。',
    refs: ['WeaponUpgradeData.lua:236','HelpText.zh-CN.sjson:2990','HelpText.zh-CN.sjson:4165','HelpText.zh-CN.sjson:8336','TraitData.lua:23832']
  },
  '弓1': {
    name: '扎格列欧斯形态', weapon: '索心弓',
    mechanic: '升级增加普通攻击的暴击几率。',
    tip: '先练习蓄力到身体闪光时松手，稳定打出强力射击，再考虑用暴击进一步放大单箭伤害。',
    refs: ['WeaponUpgradeData.lua:158','HelpText.zh-CN.sjson:3010','HelpText.zh-CN.sjson:8348','TraitData.lua:38418']
  },
  '弓2': {
    name: '喀戎形态', weapon: '索心弓',
    mechanic: '普攻最后射中的敌人会被短暂锁定，特攻排箭会追踪它。形态等级影响每轮特攻的箭数。',
    tip: '先用普攻点名要集火的敌人，再连续放特攻。锁定消失或要换目标时，重新普攻命中。',
    refs: ['WeaponUpgradeData.lua:164','HelpText.zh-CN.sjson:3048','HelpText.zh-CN.sjson:4120','TraitData.lua:40067']
  },
  '弓3': {
    name: '赫拉形态', weapon: '索心弓',
    mechanic: '投弹会把血石装进下一发普攻，箭命中敌人时触发投弹效果。形态等级影响血石掉落时间。',
    tip: '先装填，再瞄准目标蓄力放箭。多颗血石集中在一箭时，等敌人停下再放更稳。',
    refs: ['WeaponUpgradeData.lua:175','HelpText.zh-CN.sjson:3025','HelpText.zh-CN.sjson:8356','TraitData.lua:40143','TraitData.lua:40169']
  },
  '弓4': {
    name: '罗摩形态', weapon: '索心弓',
    mechanic: '普攻变重且范围更广，特攻改为弹跳三连射。特攻命中施加同甘共苦，期间普攻打中任意敌人都会让被标记者分担部分伤害。',
    tip: '先用特攻给一群敌人挂标记，再找安全角度蓄力射向容易命中的目标。',
    refs: ['WeaponUpgradeData.lua:190','HelpText.zh-CN.sjson:3068','HelpText.zh-CN.sjson:4150','HelpText.zh-CN.sjson:4155','TraitData.lua:41085']
  },
  '拳1': {
    name: '扎格列欧斯形态', weapon: '双子之拳',
    mechanic: '升级增加闪避几率，受到攻击时有机会避开伤害。',
    tip: '用短连拳打完就走，给自己留一次冲刺躲反击。把随机闪避当作失误时的保险。',
    refs: ['WeaponUpgradeData.lua:253','HelpText.zh-CN.sjson:3088','TraitData.lua:36745']
  },
  '拳2': {
    name: '塔罗斯形态', weapon: '双子之拳',
    mechanic: '特攻变为磁力勾拳，能把敌人拉近并磁化。被磁化的敌人在 6 秒内会受到更高的普攻和投弹伤害。',
    tip: '先拉近落单的敌人，再接连拳或投弹。旁边有危险地形时，先调整站位再出勾拳。',
    refs: ['WeaponUpgradeData.lua:259','HelpText.zh-CN.sjson:3103','HelpText.zh-CN.sjson:4125','TraitData.lua:33599']
  },
  '拳3': {
    name: '得墨忒尔形态', weapon: '双子之拳',
    mechanic: '普攻累计命中 12 次后，下一次特攻会连续打击多次。升级增加这次特攻的额外打击次数。',
    tip: '在小怪身上攒满命中次数，再把强化特攻留给精英或首领，出拳前先确认距离。',
    refs: ['WeaponUpgradeData.lua:270','HelpText.zh-CN.sjson:3118','HeroData.lua:38','TraitData.lua:36796']
  },
  '拳4': {
    name: '吉尔伽美什形态', weapon: '双子之拳',
    mechanic: '连续冲刺次数增加 2 次。冲刺特攻使敌人致残 4 秒，期间敌人承受与造成的伤害都会提高，结束时还会再受一次伤害。',
    tip: '用冲刺特攻施加致残后绕到侧面输出，别和伤害也被提高的敌人正面换血。',
    refs: ['WeaponUpgradeData.lua:286','HelpText.zh-CN.sjson:3133','HelpText.zh-CN.sjson:4180','HelpText.zh-CN.sjson:4185','TraitData.lua:37418']
  },
  '炮1': {
    name: '扎格列欧斯形态', weapon: '狮鹫坚炮',
    mechanic: '升级增加弹匣容量，换弹前可以连续打出更多普通子弹。',
    tip: '趁敌人转场或远离时主动换弹，留足弹药应对下一波靠近的敌人。',
    refs: ['WeaponUpgradeData.lua:111','HelpText.zh-CN.sjson:3153','HelpText.zh-CN.sjson:8364','TraitData.lua:38618']
  },
  '炮2': {
    name: '厄里斯形态', weapon: '狮鹫坚炮',
    mechanic: '让自己的特攻轰炸命中自己，可在接下来 4 秒内提高自身造成的伤害。',
    tip: '把轰炸落点放在自己准备移动到的位置，爆炸时进圈，拿到增伤再集中开火。',
    refs: ['WeaponUpgradeData.lua:117','HelpText.zh-CN.sjson:3183','HelpText.zh-CN.sjson:8376','TraitData.lua:31021']
  },
  '炮3': {
    name: '赫斯提亚形态', weapon: '狮鹫坚炮',
    mechanic: '手动装填后，下一发普攻会变成强化射击。形态等级影响这发子弹的基础伤害。',
    tip: '练习手动换弹、瞄准、打出强化弹的循环。需要高单发伤害时，不用等到打空弹匣才换弹。',
    refs: ['WeaponUpgradeData.lua:127','HelpText.zh-CN.sjson:3168','HelpText.zh-CN.sjson:8368','TraitData.lua:38889']
  },
  '炮4': {
    name: '路西法形态', weapon: '狮鹫坚炮',
    mechanic: '普攻变为伤害逐渐升高的光束。特攻部署地狱烈焰，持续伤害附近敌人，向炸弹开火可将它引爆。',
    tip: '先把地狱烈焰放到敌人必经的位置，等它们靠近再用光束引爆。',
    refs: ['WeaponUpgradeData.lua:142','HelpText.zh-CN.sjson:3198','HelpText.zh-CN.sjson:4170','HelpText.zh-CN.sjson:4175','HelpText.zh-CN.sjson:8384','TraitData.lua:38975']
  }
};
