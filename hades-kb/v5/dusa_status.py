"""Evidence-backed Hades I interactions between Doom and Privileged Status."""
import re
import unicodedata


_STATUS = (
    'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:3675-3677',
    'hades1/Scripts/MetaUpgradeData.lua:362-377',
    'hades1/Scripts/Combat.lua:3520-3524',
    'hades1/Scripts/Combat.lua:3544-3548',
)
_DOOM = (
    'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:4068-4070',
    'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:1139-1141',
    'hades1/Scripts/TraitData.lua:9520-9530',
    'hades1/Game/Projectiles/PlayerProjectiles.sjson:139-154',
)
_DAMAGE = (
    'hades1/Scripts/Combat.lua:486-498',
    'hades1/Scripts/Combat.lua:510-515',
    'hades1/Scripts/Combat.lua:546-548',
    'hades1/Scripts/Combat.lua:745-753',
)
_MERCY = (
    'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:554-556',
    'hades1/Scripts/TraitData.lua:34747-34755',
    'hades1/Scripts/Combat.lua:373-382',
)
_STACK = (
    'hades1/Game/Text/zh-CN/HelpText.zh-CN.sjson:1228-1230',
    'hades1/Scripts/TraitData.lua:10761-10772',
)

# The engine owns the order of expiry, damage and removal callbacks. Lua
# tests the live status table; it does not establish that event ordering.
_LIMIT = '如果刚好只有厄运和另一种状态，脚本没写明厄运到期时先算伤害还是先清状态，不能保证这一下必吃。'
_CARDS = {
    'damage': (
        '厄运能吃到尚方宝剑的加成，条件是伤害结算时敌人身上仍有至少两种有效的状态诅咒。'
        '每次伤害都会检查当时的状态，挂厄运时亮起尚方，并不会锁定后续伤害。'
        + _LIMIT + '想稳吃，可以让另外两种状态一起保持到厄运爆发。',
        _DOOM + _DAMAGE,
    ),
    'trigger': (
        '厄运能算尚方宝剑所需的一种状态诅咒。再挂另一种不同的有效状态，两者同时存在就能触发尚方。'
        '被挡掉的状态不计，已清掉的也不算。触发尚方和厄运爆发时能否吃到加成要分开看。'
        + _LIMIT,
        _DOOM + _DAMAGE,
    ),
    'stack': (
        '同一种状态叠几层，在尚方宝剑里都只算一种。它按不同的状态名计数，至少要两种同时生效。'
        '比如用「灭顶之灾」叠加厄运能提高伤害，但两层厄运仍只占一个名额。',
        _DOOM + _STACK,
    ),
    'mercy': (
        '「仁慈解脱」额外的40点伤害不吃尚方宝剑。它提前触发厄运，先计算厄运本体的伤害倍率并取整，再加这40点。'
        '本体能否吃到尚方，要看计算时目标身上是否仍有至少两种有效状态。'
        '仅凭脚本无法确认提前触发时厄运自身是否还计入这两种。',
        _DOOM + _DAMAGE + _MERCY,
    ),
    'verify': (
        '验证厄运能否吃到尚方宝剑，可以在同类敌人身上做对照。固定厄运等级和其他增伤，避开暴击和仁慈解脱。'
        '先只挂厄运，记下延迟跳出的伤害。再让另两种不同的有效状态一直保持到厄运爆发，'
        '凑齐三种状态，对比同一段伤害。最后只保留厄运和另一种状态再测，检查刚好两种时的结果。'
        '这是测试方法，前两组无法证明引擎清除厄运和结算的先后。',
        _DOOM + _DAMAGE + _MERCY,
    ),
}

_CAN = r'(?:到底)?(?:能不能|能否|可否|是否能|会不会|可不可以|能|会|可以|也能|也会|是否)?'
_GAIN = r'(?:吃不吃|吃到?|享受到?|受到?|获得|受益于)'
_BONUS = r'尚方(?:的?(?:伤害)?(?:增伤|加成|加伤|加成效果))?'
_THREE = r'(?:三|3)种(?:不同的?)?(?:状态诅咒|状态|诅咒)'
_TEST = (r'(?:(?:怎么|如何)(?:用|拿|靠)?' + _THREE + r'来?|' + _THREE +
         r'下?(?:怎么|如何))(?:测试|验证|实测|测)')
_TARGET = r'(?:厄运(?:能否|能不能|能|是否)?吃到?尚方|尚方对厄运的?加成|尚方和厄运|厄运和尚方|尚方|厄运)'


def _identify(q):
    if re.fullmatch(_TEST + _TARGET + '|' + _TARGET + _TEST, q):
        return 'verify'
    if re.fullmatch(
        r'(?:有了?|带了?)?(?:灭顶之灾的?)?(?:同一种状态|同一状态|同一个状态|同一种诅咒|同名状态|(?:(?:两|2|多)层)?厄运|灭顶之灾)'
        r'(?:叠加?|多层|叠了?)?(?:两|二|2|多)?(?:次|层)?' + _CAN +
        r'(?:叠出|算作?|算成|当作|凑出|凑满)(?:尚方的?)?(?:两|二|2)种(?:状态诅咒|状态|诅咒)?'
        r'|(?:单靠|只靠|光靠)?(?:灭顶之灾|(?:两|2|多)层厄运|叠加厄运|厄运叠层|同一种状态叠层)' +
        _CAN + r'(?:单独)?触发尚方', q
    ):
        return 'stack'
    if re.fullmatch(
        r'仁慈(?:的|触发的?)?(?:厄运)?(?:额外|附加|追加)?(?:的)?(?:40点?)?(?:伤害|加伤)?' +
        _CAN + _GAIN + _BONUS +
        r'|尚方' + _CAN + r'(?:加成|增加|影响)仁慈(?:的)?(?:额外)?(?:40点?)?伤害', q
    ):
        return 'mercy'
    if re.fullmatch(
        r'(?:挂上?|施加)?厄运' + _CAN + r'(?:触发|开启|激活|点亮)尚方'
        r'|厄运(?:算不算|算|是|是不是)尚方(?:的)?(?:一种|一个)?(?:状态诅咒|状态|诅咒)'
        r'|尚方(?:算不算|算|计算|包括)厄运', q
    ):
        return 'trigger'
    if re.fullmatch(
        r'厄运(?:的)?(?:爆发时?|触发时?|结算时?|延迟)?(?:伤害)?' + _CAN + _GAIN + _BONUS +
        r'|尚方' + _CAN + r'(?:给厄运加伤|加成厄运(?:伤害)?|提高厄运(?:伤害)?|增加厄运伤害)'
        r'|尚方对厄运(?:伤害)?(?:有用|生效|有效|有加成|有增伤)'
        r'|厄运吃尚方(?:是)?(?:看|按)?(?:施加|挂上|触发)(?:时)?还是(?:伤害)?结算时?', q
    ):
        return 'damage'
    return None


def lookup(question):
    """Return a checked, one-game answer for a single interaction only."""
    if not isinstance(question, str) or not 0 < len(question) <= 120:
        return None
    text = unicodedata.normalize('NFKC', question).lower()
    text = re.sub(r'hades\s*i(?![a-z])', '一代', text)
    q = re.sub(r'\s+', '', text).rstrip('?!。')
    q = re.sub(r'^(?:请问|我想知道|我想问下|请告诉我|麻烦|请)[,、]?', '', q)
    q = re.sub(r'^(?:(?:哈迪斯|黑帝斯|hades|哈)[1一]代?|第一代|一代|初代|1代)(?:中|里|的)?[,、]?', '', q)
    q = q.replace('尚方宝剑', '尚方').replace('仁慈解脱', '仁慈')
    q = re.sub(r'[吗么嘛呢呀啊]$', '', q)
    key = _identify(q)
    if key is None:
        return None
    answer, extra = _CARDS[key]
    return {'answer': '【一代】' + answer, 'sources': list(_STATUS + extra), 'intent': 'effect'}
