"""Narrow Hades I identity lookups. Never infer a spouse from a bond unlock."""
import re
import unicodedata


def _text(file, lines):
    return f'hades1/Game/Text/zh-CN/{file}.zh-CN.sjson:{lines}'


def _lua(file, lines):
    return f'hades1/Scripts/{file}.lua:{lines}'


_ZAG = r'(?:扎格列欧斯|扎格列乌斯|扎格|zagreus|冥界王子)'
_LORD = r'(?:冥王哈迪斯|哈迪斯|黑帝斯|hades|冥王|老爹)'
_FURIES = r'(?:复仇三姐妹|复仇女神三姐妹|复仇三女神|三位复仇女神)'
_WHO = r'(?:是谁|是谁呀|是谁啊|是谁呢|是何人|是哪位|是谁来着|是什么人|是什么神|是什么角色|是个什么样的人)'
_INTRO = r'(?:(?:能不能|可以)?(?:介绍|讲|说)(?:一下|下|一讲|一说|讲|说)?)'
_PARTNER = re.compile(
    _ZAG + r'(?:的)?(?:配偶|伴侣|老婆|妻子|丈夫|老公|恋人|对象)(?:是谁|是哪位|有谁|都有谁|有哪些)'
    r'|' + _ZAG + r'(?:和谁结婚了?|跟谁结婚了?|娶了谁|结婚了吗|有(?:配偶|伴侣|妻子|老婆)吗)'
    r'|谁是' + _ZAG + r'的(?:配偶|妻子|伴侣|恋人)'
)

_CARDS = {
    'prince': (
        '扎格列欧斯是你在《哈迪斯》一代操控的冥界王子，冥王哈迪斯的儿子。'
        '他在冥王圣殿长大，跟阿喀琉斯学过武艺。每次从圣殿出发尝试逃离冥界的就是他。',
        (_text('HelpText', '8808-8810'), _text('CodexText', '554-555'),
         _lua('NPCData', '2958-2962')),
    ),
    'relationship': (
        '扎格列欧斯没有剧情指定的固定配偶。你可以选择和墨纪拉、塔纳托斯发展恋情，'
        '也可以同时接受两人的感情，或只做朋友。杜莎的故事线最终落在友谊上。',
        (_text('MiscText', '137-150'), _text('HelpText', '12832-12836'),
         _lua('DeathLoopData', '3261-3344'), _lua('DeathLoopData', '3530-3600'),
         _lua('DeathLoopData', '3777-3779'), _lua('NPCData', '25324-25335')),
    ),
    'lord': (
        '哈迪斯是统治冥界的冥王，也是主角扎格列欧斯的父亲。'
        '在圣殿里，他忙着处理亡者的事务。王子逃到地表时，挡在最后一关的通常也是这位老爹。',
        (_text('HelpText', '8768-8769'), _text('CodexText', '554-555'),
         _text('CodexText', '586-587'), _lua('RoomDataStyx', '727-750'),
         _lua('EncounterData', '3799-3806')),
    ),
    'furies': (
        '复仇三姐妹是镇守塔耳塔罗斯出口的三位复仇女神。'
        '大姐墨纪拉擅长用鞭子，在冥王圣殿也能见到她。'
        '阿勒克图会积攒怒气，暴怒后移动更快。'
        '提西福涅总喊着“杀人犯”，她的战斗会随阶段切换场地。',
        (_text('HelpText', '8867-8909'), _text('CodexText', '650-651'),
         _lua('RoomDataTartarus', '273-294'), _lua('RoomDataTartarus', '426-433'),
         _lua('RoomDataTartarus', '523-530'), _lua('EnemyData', '13130-13162'),
         _lua('EnemyData', '15255-15374'), _lua('RoomPresentation', '5160-5208')),
    ),
}


def _identify(q):
    if _PARTNER.fullmatch(q):
        return 'relationship'
    if re.fullmatch(_FURIES + r'(?:分别)?(?:是谁|是哪三位|是哪三个|有哪三个|有哪几位|有谁|都有谁|叫什么名字|叫什么)', q):
        return 'furies'
    for key, subject in (('prince', _ZAG), ('lord', _LORD), ('furies', _FURIES)):
        if re.fullmatch(subject + _WHO + '|谁是' + subject, q):
            return key
        # “介绍一下哈迪斯” can also ask for a game overview.
        if key == 'lord':
            subject = r'(?:冥王哈迪斯|哈迪斯本人|冥王|老爹)'
        if re.fullmatch(_INTRO + subject + r'(?:吧|吗)?|' + subject + r'(?:的人物介绍|角色介绍)', q):
            return key
    return None


def lookup(question):
    """Return only complete, single-topic matches, leaving other intents untouched."""
    if not isinstance(question, str) or not 0 < len(question) <= 120:
        return None
    text = unicodedata.normalize('NFKC', question).lower()
    text = re.sub(r'hades\s*i(?![a-z])', '一代', text)
    q = re.sub(r'\s+', '', text).strip('?!。')
    q = re.sub(r'^(?:请问|我想知道|我想问下|请告诉我|麻烦|请)[,、]?', '', q)
    q = re.sub(r'^(?:(?:哈迪斯|黑帝斯|hades|哈)[1一]代?|第一代|一代|初代|1代)(?:中|里|的)?[,、]?', '', q)
    key = _identify(q)
    if key is None:
        return None
    answer, sources = _CARDS[key]
    return {'answer': '【一代】' + answer, 'sources': list(sources), 'intent': 'identity'}
