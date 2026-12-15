# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'D:\数据文件\项目\Hades杜莎bot\_work\gap29_hades2_aspects.json'
d = json.load(open(p, encoding='utf-8'))

fix = {
    'StaffClearCastAspect': [
        "Scripts/WeaponShopData.lua: 191-231（StaffClearCastAspect 定义、Cost、GameStateRequirements）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 4549-4551（PlantGLotus = 莲花）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3529-3531（OreIMarble = 大理石）",
    ],
    'StaffSelfHitAspect': [
        "Scripts/WeaponShopData.lua: 232-267（StaffSelfHitAspect 定义、Cost = { MixerGBoss = 1, OreGLime = 3 }）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3765-3788（MixerGBoss = 珍珠，含 _Details 掉落来源）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3481-3483（OreGLime = 石灰岩）",
    ],
    'StaffRaiseDeadAspect': [
        "Scripts/WeaponShopData.lua: 268-318（StaffRaiseDeadAspect 定义、Cost、PathTrue = CirceGrantsHiddenAspect01）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 4702-4720（PlantQFang = 尖牙，含 _Details 采集地点）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3789-3791（MixerHBoss = 泪珠）",
    ],
    'DaggerBlockAspect': [
        "Scripts/WeaponShopData.lua: 321-356（DaggerBlockAspect 定义、Cost = { OreHGlassrock = 1, OreFSilver = 15 }）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3505-3524（OreHGlassrock = 曜石，含 _Details 镐矿开采）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3447-3449（OreFSilver = 银矿）",
    ],
    'MixerGBoss': [
        "Scripts/ResourceData.lua: 45-78（MixerGBoss 定义、IconPath = Items\\Resources\\Boss\\MixerGBoss、拾取语音 A Pearl）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3765-3788（名称「珍珠」、说明、MixerGBoss_Details 掉落来源、Flavor）",
        "Scripts/WeaponShopData.lua: 238-242（StaffSelfHitAspect 的 Cost = { MixerGBoss = 1, ... }）",
    ],
    'PlantQFang': [
        "Scripts/ResourceData.lua: 763-795（PlantQFang 定义、InheritFrom BaseResource + BasePlant、拾取语音 A Fang）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 4702-4720（名称「尖牙」、PlantQFang_Details 奥林匹斯山顶采集、Flavor）",
        "Scripts/WeaponShopData.lua: 274-278（StaffRaiseDeadAspect 的 Cost = { PlantQFang = 2, ... }）",
    ],
    'OreHGlassrock': [
        "Scripts/ResourceData.lua: 1783-1820（OreHGlassrock 定义、InheritFrom BaseResource + BaseOre、H_Bridge01 为拾取语音条件）",
        "Game/Text/zh-CN/HelpText.zh-CN.sjson: 3505-3524（名称「曜石」、OreHGlassrock_Details 哀悼原野镐矿开采、Flavor）",
        "Scripts/WeaponShopData.lua: 327-331（DaggerBlockAspect 的 Cost = { OreHGlassrock = 1, ... }）",
    ],
}

for e in d['entries']:
    if e['id'] in fix:
        e['sources'] = fix[e['id']]

json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('rewritten', len(d['entries']), 'entries')
for e in d['entries']:
    print(' ', e['id'], '->', len(e['sources']), 'sources')
