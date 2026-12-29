"""Build a short response out of checked effects and play suggestions.

The decisions here are about which facts answer the question. They never
execute model-proposed code, place orders, or address a QQ account.
"""
import re
import dusa_query as dq
import dusa_kb as kb

# Core mechanics have different triggers from their unlock requirements.
ACTIVE=re.compile(r'触发|生效|命中|叠加|叠层|怎么吸|回血|怎么回|吸血|恢复|引爆|充能|取消|召回')
ACQUIRE=re.compile(r'获得|开锁|解锁|唤醒|揭示|怎么出|入手|开隐藏|激活形态|人情|好感')
MOVEMENT=re.compile(r'怎么走位|如何走位|走位技巧|如何躲|怎么躲|如何站位|怎么站位|站哪|站位建议|怎么拉扯')
NO_MANA=re.compile(r'没(?:有)?(?:魔力|魔|蓝)|魔力(?:不够|不足|用完|耗尽)|蓝(?:量)?(?:不够|用完|不足|空了)|缺蓝|缺魔|断蓝|回蓝慢')
FILTER=re.compile(r'名人堂|通关记录|截图|视频|分段|特定局|群友|群文件|旧版|补丁|移除|发布时间|版本历史|bug|模组|mod|新版本|更新后|热度|恐惧|[0-9]热|手柄|改键|键鼠|输入法|互斥|兼容|能拿|能出|哪些锤|前置|能否获得|基础面板')
THUNDER=(
 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:639-641',
 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:740-742',
 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:4053-4055',
 'hades1/Scripts/TraitData.lua:26245-26274',
 'hades1/Scripts/TraitData.lua:1246-1255',
 'hades1/Scripts/WeaponSets.lua:110-118',
 'hades1/Scripts/Powers.lua:132-143',
 'hades1/Scripts/TraitData.lua:337-341',
 'hades1/Game/Projectiles/PlayerProjectiles.sjson:7534-7558',
 'hades1/Game/Projectiles/PlayerProjectiles.sjson:7586-7593',
 'hades1/Scripts/EnemyAI.lua:2355-2362',
 'hades1/Scripts/EnemyAI.lua:2171-2176',
 'hades1/Scripts/TraitData.lua:36460-36500',
 'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:504-506',
)
MANA=(
 'hades2/Scripts/TraitData_Apollo.lua:1890-1944',
 'hades2/Scripts/PowersLogic.lua:5553-5559',
 'hades2/Scripts/TraitData_Hera.lua:1708-1753',
 'hades2/Scripts/PowersLogic.lua:5119-5141',
 'hades2/Scripts/ManaLogic.lua:203-216',
)

def is_wrong_intent(scope,hit):
    question=scope.text
    kind=hit.get('intent')
    if kind=='unlock' and ACTIVE.search(question) and not ACQUIRE.search(question) and scope.weapons:
        return True
    if kind=='identity' and scope.weapons and (scope.slots or ACTIVE.search(question) or
            re.search('玩法|用法|走位|注意|装备|区别|打法|搭配|祝福|脉冲|锤|配装|实战',question)):
        return True
    if kind=='effect' and NO_MANA.search(question) and not re.search('魔力|回蓝|蓝量',hit['answer']):
        return True
    return False

def retrieve(q,scope):
    if scope.conflict or len(scope.weapons)!=1 or len(scope.slots)>1:return None
    question=scope.text
    if FILTER.search(question) or ACQUIRE.search(question):return None
    if re.search('首领|boss|敌人叫|克洛诺斯|提丰|堤丰|独眼巨人|忒休斯|冥王|老爹|奇美拉|海德拉|黑帝斯|墨纪拉|三头犬|复仇女神|色欲|泰坦|机关|陷阱',question):return None
    weapon=scope.weapons[0]
    form=dq.form_card(weapon)
    row=dq.WEAPONS[weapon]
    def reply(body,extra=()):
        prefix='【'+dq.tag(scope.game)+'】'+weapon+' · '+row['name']+'\n'
        return dict(answer=prefix+body, sources=list(dict.fromkeys(form['sources']+list(extra))),intent='effect')
    if weapon=='盾3' and scope.slots==(('hades1','雷霆乱舞'),) and re.search('静电释放|心惊胆战|静电|落雷|雷击频率',question):
        if re.search('伤害多少|品质|总伤|升级|石榴|概率|几级|每秒几次|dps|百分比',question):return None
        timing=('飞盾自身的重复判定间隔是 0.3 秒。雷特落雷的 0.2 秒是弹体伤害免疫参数，不能直接当作全局落雷冷却或固定命中次数。\n'
                if re.search('间隔|频率|冷却|cd|每秒',question) else '')
        return reply('雷特「雷霆乱舞」命中引雷，配「静电释放」让敌人带上心惊胆战。留盾在怪身上，侧移躲招，怪走远再召回重投。\n'
                     +timing+'静电等敌人发起攻击时才额外落雷，不要求打中你，也不会每次飞盾命中都结算。通常触发后就清除；有「冷酷聚变」时攻击不清除，但状态仍有时限。',THUNDER)
    if scope.slots or dq.ASK_NUM.search(question) or dq.ASK_RESOURCE.search(question):return None
    if weapon=='矛4' and re.search('回血|吸血|回生命|旋转治疗',question) and not re.search('叠加|速度|回血量|几滴|减半|能否配|配什么|强不强|加成|最高|上限',question):
        base=next((r for r in kb.lookup['矛4'] if r['intent']=='effect' and '吸血' in r['answer']),None)
        if base:
            return reply('回血靠蓄力横扫放出的旋刃命中敌人，普通戳刺不会吸血。'+row['tip']+
                         '关羽形态会降低生命上限和回复量，别为了吸血硬扛伤害。',base['sources'])
    if scope.game=='hades2' and NO_MANA.search(question) and not re.search('伤害|上限|能叠|哪个神|卡牌|誓约|阿卡|几次|几层|赫拉|阿波罗|祝福冲突',question):
        if not re.search('怎么|如何|怎么办|还要|继续|还是|要不要|没蓝了|能回蓝吗',question):return None
        if re.search('回血|特殊资源|神力|灰烬|巫术|怒气',question):return None
        lead='先停下蓄力，用普通攻击或特技过渡。'
        if weapon=='杖3':
            lead+='已经放出的Ω招式能在原位置继续生效，趁它重复时走位，不必马上覆盖。'
        recovery=('放法阵本身不等于回蓝。拿到阿波罗的「明光汇流」后，等法阵消散才回复魔力。'
                  '另一条路线是赫拉的「祖荫汇流」，魔力不够支付招式且可用上限足够时，会预留部分魔力并回满。两者属于同一个回蓝槽。')
        return reply(lead+'\n'+recovery,MANA)
    if MOVEMENT.search(question) and not re.search('首领|boss|招式|阶段|哪关|怎么躲.{1,10}攻击|怎么躲.{1,10}招|敌人是|无敌|祝福|锤子|冷却|伤害|数值',question):
        if weapon=='黑4':
            return reply('别把飞弹落点放在敌人正面。等对方出招后，从侧面接近自己Ω特技的爆炸位置，吸收爆炸叠灭世。'
                         '下一次Ω攻击会向前突进，先确认身后有退路，再沿敌人侧面穿过去。突进后层数重置，别继续站在原地。')
    return None
