"""Source-backed Hades II story gates, separate from combat and route unlocks."""
import re
import unicodedata


def _lua(name, lines):
    return f'hades2/Scripts/{name}.lua:{lines}'


def _zh(lines, name='HelpText'):
    return f'hades2/Game/Text/zh-CN/{name}.zh-CN.sjson:{lines}'


_SPELL = (
    _lua('WorldUpgradeData', '370-398'), _zh('6149-6151'), _zh('3836-3838'),
    _zh('3966-3968'), _zh('14240-14242'),
)
_COST = '1 份玄象砂、4 颗虚空之眼和 1 件吉加罗斯'
_CARDS = {
    'story': (
        '要在剧情上彻底击败提丰，关键是先施展「魔物解离」，再上地表打赢他。\n'
        '① 地底击败克洛诺斯收集玄象砂，地表击败提丰收集虚空之眼。继续推进地底扎格列欧斯的剧情，去他的卧室取吉加罗斯。\n'
        f'② 在三岔路口的大锅用{_COST}施展「魔物解离」。只打赢普通提丰不会推进到这一步。\n'
        '③ 再走正常地表路线击败提丰，记得拾取额外掉落的「熵」。之后地表会暂时封锁。'
        '用 7 份玄象砂和 1 份熵施展「时间消逝」，再走地底推进克洛诺斯和扎格列欧斯的剧情，主线结局后地表重新开放。',
        _SPELL + (
            _lua('RoomDataI', '1253-1254'), _lua('ConsumableData', '1973-1979'),
            _lua('RoomDataQ', '2003-2028'), _lua('ConsumableData', '2025-2044'),
            _lua('EnemyData_TyphonHead', '23-30'), _lua('PresentationBiomeQ', '2400-2422'),
            _lua('RequirementsData', '3250-3257'), _lua('WorldUpgradeData', '298-308'),
            _lua('ObjectiveData', '1119-1155'), _lua('NPCData', '8519-8534'),
            _lua('PresentationBiomeI', '2453-2466'), _zh('4029-4031'), _zh('6119-6121'),
            _zh('4220-4227', '_NPCData'),
        ),
    ),
    'spell': (
        '「魔物解离」首次解锁要推进两条路线。地底推进到和过去的扎格列欧斯第 2 次会面，'
        '地表推进到在宫殿和宙斯第 2 次会面。\n'
        '地表通关后回去找赫卡忒，别漏掉她询问提丰战利品的对话。'
        '这些前置完成后，在到过提丰或克洛诺斯首领房的那一轮回家继续和她交谈，直到获得咒语。'
        f'施法需要{_COST}。',
        _SPELL + (
            _lua('NPCData_Hecate', '2204-2243'), _lua('NPCData_Hecate', '2263-2301'),
            _lua('NPCData_Hecate', '6233-6273'), _lua('NPCData', '7904-7921'),
            _lua('NPCData', '9640-9654'), _lua('RoomDataI', '1200-1254'),
            _lua('RoomDataQ', '1988-2003'), _lua('RoomDataQ', '2351-2354'),
        ),
    ),
    'spear': (
        '缺吉加罗斯就走地底。击败克洛诺斯后，继续通过卧室的镜子和过去的扎格列欧斯交谈，'
        '直到墨利诺厄请哥哥把吉加罗斯留在卧室。\n'
        '下一次到卧室，先与床互动，等镜子亮起，先取走房间里的吉加罗斯，再去照镜子。'
        '如果还没谈到留矛，就继续推进兄妹对话，单刷提丰拿不到它。',
        (_zh('14240-14242'), _zh('4220-4227', '_NPCData'), _lua('NPCData', '8399-8431'),
         _lua('RoomDataI', '1253-1260'), _lua('RoomDataI', '3451-3457'), _lua('RoomDataI', '3519-3550'),
         _lua('RoomDataI', '3564-3587'), _lua('RoomDataI', '3609-3646'),
         _lua('PresentationBiomeI', '1018-1031'), _lua('PresentationBiomeI', '1061-1116'),
         _lua('PresentationBiomeI', '1138-1158')),
    ),
}

_OTHER = re.compile(
    r'一代|初代|1代|(?:哈迪斯|黑帝斯|哈|hades)(?:1|一|i(?!i))|旧版|抢先体验|补丁|mod|神话|'
    r'地表.{0,12}(?:锁|封|关了|上不去|掉血|扣血|打不开|进不去|不能去)|'
    r'(?:复锁|封锁|上不去|重开|再开|解锁|打不开|不能.{0,3}[去上]|进不去).{0,6}地表|'
    r'配装|祝福|武器推荐|战斗技巧|招式|怎么躲|走位|打法|恐惧|伤害|血量|机制解析'
)


def lookup(question):
    if not isinstance(question, str) or not 0 < len(question) <= 180:
        return None
    q = re.sub(r'[\s,，。?！!？「」]+', '', unicodedata.normalize('NFKC', question).lower())
    q = q.replace('堤丰', '提丰')
    if _OTHER.search(q):
        return None
    if '吉加罗斯' in q and re.search(r'哪里|在哪|哪拿|哪来|哪找|(?:如何|怎么|怎样|咋)(?:才能|才|能)?(?:拿|得|找|取|获|解锁|获得)|缺|少了|找不到|没拿到|拿不到|获取|获得|入手|不出现|来源', q):
        key = 'spear'
    elif '魔物解离' in q and re.search(r'配方|解锁|前置|触发|条件|出现|没出|不出|没有|没给|拿到|获取|获得|在哪|哪里|材料|怎么开|怎么学|怎么做', q):
        key = 'spell'
    elif ('提丰' in q and re.search(r'剧情|真正|彻底|永久|永远|铲除|不再复活|魔物解离', q)
          and re.search(r'击败|打败|战胜|干掉|解决|击杀|杀死|杀掉|消灭|打死|消除|铲除|不再复活|怎么打|如何打', q)):
        key = 'story'
    else:
        return None
    answer, sources = _CARDS[key]
    return {'answer': '【二代】' + answer, 'sources': list(sources), 'intent': 'unlock'}
