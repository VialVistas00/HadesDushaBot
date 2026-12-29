// Synthetic holdout for final utility evaluation. Never feed these pairs to
// the judge's prompt, calibration examples or learning pipeline.
export const heldout = [
  {question:'涅墨西斯剑准备打一轮冲刺普攻，起手按什么？',answer:'先放特攻开暴击窗口，贴近目标后接冲刺普攻。',expected:'specific'},
  {question:'喀戎弓想让箭追另一个目标，怎么换锁定？',answer:'罗摩弓先用特攻给周围敌人挂标记，再用重箭打其中一个。',expected:'off_topic'},
  {question:'带着黑暗再生，选门时该留意什么奖励？',answer:'根据当前情况做选择，越熟悉自己的习惯就越容易判断。',expected:'generic'},
  {question:'二代下地表前，怎么解除离开冥界后持续掉血的限制？',answer:'一代逃出冥界后，沿着积雪的小路走到尽头就能找到母亲。',expected:'off_topic'},
  {question:'拿美狄亚头骨时，打出来的骷髅留在身边，接着怎么引爆？',answer:'贴近后用特技撞中敌人，身边存着的头骨就会一起炸开。',expected:'specific'},
  {question:'水仙花原野里那种会追人的怪叫什么？',answer:'只凭会追人这一点还认不出来。能描述一下外形吗？',expected:'abstain'},
  {question:'盾四已经装好血石，接下来怎么把投弹打出去？',answer:'赫拉弓装好血石后，拉弓瞄准，让下一箭带着投弹命中。',expected:'off_topic'},
  {question:'双子之拳的塔罗斯形态能把躲在远处的小怪拉过来吗？',answer:'能，朝那只小怪用特攻，磁力勾拳会把它拉近。',expected:'specific'},

  {question:'卡戎斧怎么主动引爆自己脚下的普通法阵？',answer:'先放普通法阵，再让蓄力的Ω特技打中这个法阵。',expected:'specific'},
  {question:'我已经拿到战患轮回了，实战中怎样让旋风伤害越打越高？',answer:'要解锁战患轮回的出现资格，可以先拿利刃冲刺，再补黑色金属。',expected:'off_topic'},
  {question:'第一次进冥府神庙，要怎么挑有狗粮的那条路？',answer:'没有必要太纠结，按自己的喜好来就好，多试几次就有经验了。',expected:'generic'},
  {question:'一代的神圣冲刺在什么时机用才能把飞弹弹回去？',answer:'二代冲刺之后继续按住移动键可以进入奔跑，适合拉开距离。',expected:'off_topic'},
  {question:'把雅典娜的神圣乱舞装到弓上，哪个动作能反弹？',answer:'用弓的特攻打出一排箭，让它们迎着来袭的飞弹飞过去。',expected:'specific'},
  {question:'我这场用赫斯提亚炮破纪录时，最后一把锤子选了什么？',answer:'这局的记录里看不到最后一次选锤，无法确认。',expected:'abstain'},
  {question:'厄运已经挂上了，怎样用仁慈解脱提前引爆？',answer:'灭顶之灾允许继续施加厄运，重复挂上去能提高它的伤害。',expected:'off_topic'},
  {question:'打完一层后想换信物，圣殿里要先买哪类设施？',answer:'在承包商那里购买区域间的信物柜，之后就能在区域之间换信物。',expected:'specific'},

  {question:'用潘形态双刀时，想让飞刃追着怪飞，法阵放在哪？',answer:'把法阵放在目标脚下。趁敌人还在圈里，朝它放特技。',expected:'specific'},
  {question:'二代我想专门补回蓝，阿波罗哪一项祝福可以回魔力？',answer:'阿波罗的光耀打击能扩大攻击范围，清理挤在一起的敌人很好用。',expected:'off_topic'},
  {question:'拳套打小怪总被围住，具体怎么脱身？',answer:'多练习，多观察，保持冷静，记得根据局势随机应变。',expected:'generic'},
  {question:'我想看没有固定种子的通关记录，哪局最快？',answer:'固定种子组里最快的是用贝奥武夫盾通关的那一局。',expected:'off_topic'},
  {question:'拿到波塞冬剑后，已经嵌进敌人的血石怎么提前取回来？',answer:'靠近那名敌人，让剑的特攻命中它，就能把血石打出来。',expected:'specific'},
  {question:'死神镰刀这套打法在上次补丁前的暴击上限是多少？',answer:'现有资料没保存那次更新以前的数值，没法确定旧上限。',expected:'abstain'},
  {question:'不带雅典娜祝福，哪个冲刺能把敌人推到墙上？',answer:'我会带雅典娜的神圣冲刺，迎着远程弹幕冲过去可以反弹。',expected:'off_topic'},
  {question:'大剑亚瑟形态要怎么把减速区域放到怪物经过的路上？',answer:'提前站到怪要经过的位置用特攻放下结界，再退到边缘准备挥剑。',expected:'specific'},

  {question:'宙斯盾飞出去以后，我还能在原地用盾敲人吗？',answer:'可以。特攻让飞盾在外面转的时候，本体仍能用普攻打近身的敌人。',expected:'specific'},
  {question:'两个状态都在同一只怪身上，尚方宝剑的伤害加成算给谁？',answer:'家族宠儿按你拿过多少位不同神祇的祝福来提高伤害。',expected:'off_topic'},
  {question:'新手打双雄先集中火力打哪一个比较好？',answer:'两种选择都可以，因人而异，适合自己的节奏最重要。',expected:'generic'},
  {question:'开局不想带神的信物，还有什么信物能直接加生命上限？',answer:'出门先戴宙斯的雷印，尽早找他的特攻祝福。',expected:'off_topic'},
  {question:'厄里斯炮的炸弹落下时，自己要躲开还是走进去？',answer:'为了触发形态增伤，要让自己处在特攻的爆炸范围内，吃到增益再开火。',expected:'specific'},
  {question:'那段教学里作者第一次进商店是在第几个房间？',answer:'我没有找到能对应那一段的房间编号，暂时答不上来。',expected:'abstain'},
  {question:'墨利诺厄形态的双刀靠什么站位打出背刺增伤？',answer:'阿尔忒弥斯形态可以在引导Ω攻击时正面格挡，等敌人出手再蓄力。',expected:'off_topic'},
  {question:'想反复利用摩墨斯的余效，怪还站在原地时要一直重放同一种Ω吗？',answer:'先让原位置的余效继续打。重放同类Ω会替换它，这段空当可以换另一种Ω。',expected:'specific'}
];
