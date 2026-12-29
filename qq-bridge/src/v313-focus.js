// Independent of retrieval: apply the same contract to guides, generated
// text, composed replies, and answers proposed by the research worker.
const form=/([剑盾弓拳炮矛杖斧刀炬黑骷])([一二三四1-4])(?!\d|[层段秒点次级])/gu;
export const simplify=s=>s.normalize('NFKC').toLowerCase().replace(/(法杖|双刀|火炬|战衣|黑甲|头骨)(?=\s*[一二三四1-4])/g,
 w=>({法杖:'杖',双刀:'刀',火炬:'炬',战衣:'黑',黑甲:'黑',头骨:'骷'})[w])
 .replace(/\s+/g,'').replace(form,(_,w,n)=>w+(+n||'一二三四'.indexOf(n)+1))
 .replace(/([剑盾弓拳炮矛杖斧刀炬黑骷])([1-4])(与|和|、|跟|及|或)([1-4一二三四])(?![0-9层段秒点次级热])/g,
 (_,w,n,join,m)=>w+n+join+w+(+m||'一二三四'.indexOf(m)+1));
export function excludedForms(q){
 const s=simplify(q),out=new Set();
 for(const m of s.matchAll(/(?:除了?|不考虑|排除|不要|不算|不用|不想玩|不想用|不包括)((?:[剑盾弓拳炮矛杖斧刀炬黑骷][1-4](?!\d)(?:与|和|、|跟|及|或)?)+)/g)){
  if(!/其他|其它|还有|以外|之外|换|替代|另|哪些|什么|推荐|哪个|哪把/.test(s))continue;
  for(const w of m[1].match(form)||[])out.add(w);
 }
 return out;
}
const dashes=['神圣冲刺','利刃冲刺','雷霆冲刺','海潮冲刺','激情冲刺','猎人冲刺','冷风冲刺','醉酒冲刺'];
const build=/构筑|配装|流派|搭配|bd/i;
const buildWords=/祝福|强化|锤子|信物|打击|绝技|之环|汇流|[战爱雷慧冰酒海猎光](?:普|特|投|冲)|乱舞|核心|攻击加成/;
export function missedTarget(question,answer,source){
 const q=simplify(question).replace(/倪克斯/g,'尼克斯'),a=simplify(answer).replace(/倪克斯/g,'尼克斯');
 const excludes=excludedForms(q);
 if([...excludes].some(w=>a.includes(w)))return true;
 if(/手柄|摇杆|键鼠|键盘/.test(q)&&/操作|怎么玩|怎么用|出招|连招|怎么打|按键|改键/.test(q)&&
    !/手柄|摇杆|键鼠|键盘|按键|键位|扳机|肩键/.test(a))return true;
 if(/开局|出门|起手|先选|首选/.test(q)&&/信物|纪念品/.test(q)&&!/信物|纪念品/.test(a))return true;
 if(/好感|心锁|解心|锁心/.test(q)){
  const target=q.match(/(?:与|跟|给|和|对)?(哈迪斯|黑帝斯|hades|老爹|杜莎|宙斯|尼克斯|塔纳托斯|阿喀琉斯|墨纪拉|西西弗斯)(?:本人)?的?(?:好感|心锁|锁心)/)?.[1];
  if(target&&(/哈迪斯|黑帝斯|hades|老爹/.test(target)? !/哈迪斯|黑帝斯|hades|老爹|冥王/.test(a):!a.includes(target)))return true;
 }
 if(/伴偶|玩偶/.test(q)&&/(?:打|对|挑战|面对)(?:哈迪斯|hades|老爹|冥王)|爹战|最终战/.test(q)&&
    /使用|召唤|放不出|用不了|授权|能用/.test(q)&&!/最终战|爹战|授权|许可|允许|对战时/.test(a))return true;
 if(/形态对比/.test(a)&&build.test(q)&&!/构筑|搭配|配装|祝福|锤子/.test(a)&&!/形态对比|区别/.test(q))return true;
 if(/【实战建议】|【资料综合】/.test(a)&&/怎么玩|如何玩|怎么配|构筑/.test(q)){
  const ids=q.match(form)||[];
  if(ids.length===1&&!a.includes(ids[0]))return true;
 }
 // Do not suggest an explicitly excluded choice as the primary action.
 for(const m of q.matchAll(/(?:不要|不带|不选|别用|不想拿|不用|除了|排除|禁用)(?:「)?([一-龥]{2,12})/g)){
  const name=m[1].split(/的配装|的构筑|的搭配|的玩法|还有|以外|之外|怎么|如何|配什么|推荐|行吗/)[0];
  if(name.length>=2&&a.includes(name)&&!/(?:不用|不选|别拿|不带|不需要|没拿|缺少|没有|替代|换成|换掉|不依赖)/.test(a))return true;
 }
 if(/矛4|关羽/.test(q)&&/回血|吸血/.test(q)&&!/解锁|唤醒/.test(q)&&!/吸血|回血|恢复生命|回复生命/.test(a))return true;
 if(/没蓝|魔力不足|魔力不够|回蓝慢|没魔|断蓝/.test(q)&&!/回蓝|恢复魔力|回复魔力|回魔|魔力消耗|魔力不够/.test(a))return true;
 if(/静电释放|心惊胆战/.test(q)&&/触发|注意|生效|结算|冷却/.test(q)&&!/静电释放|心惊胆战/.test(a))return true;
 if(/落雷|雷击/.test(q)&&/冷却|间隔|频率/.test(q)&&!/冷却|间隔|频率|免疫/.test(a))return true;
 if(/怎么玩|如何上手|怎么玩好|怎么操作/.test(q)&&!q.includes('冲刺')&&
    (q.match(form)||[]).length===1&&dashes.some(name=>a.includes(name))&&
    !/形态|[盾剑弓矛炮拳杖炬斧刀黑骷][1-4]|普攻|特技|特攻|投弹|法阵|蓄力|攻击键|连招|连段|冲刺攻击|主武器/.test(a))
   return true;
 const dash=/利刃冲刺|阿瑞斯的?冲刺|战神的?冲刺|(?<!实)战冲/.test(q);
 if(dash&&/面板|数值|伤害|间隔|持续|每跳|怎么用|如何使用/.test(q)&&
    !/利刃冲刺|战冲|剑刃旋风|战神冲刺/.test(a))return true;
 if(/冲刺祝福/.test(q)&&/比较|对比|区别|各种|各个/.test(q)&&dashes.filter(d=>a.includes(d)).length<2)return true;
 if(build.test(q)&&!/资料|旧版|视频|通关|战绩|名人堂|截图|出处|来源|前置|流派名|黑话|是什么意思|什么叫/.test(q)){
  const ids=[...new Set(q.match(form)||[])].filter(w=>!excludes.has(w));
  if(ids.length>=2&&ids.some(w=>!a.includes(w)))return true;
  if((/形态对比/.test(a)||ids.length>=2||source==='experience')&&!buildWords.test(a))return true;
 }
 if(/(?:有啥|有什么|是啥|什么)(?:效果|特性|被动)|形态机制/.test(q)&&source==='experience'&&!/形态|效果|被动|机制/.test(a))return true;
 if(source==='kb'&&/【资料综合】|【实战建议】/.test(a)&&!build.test(q)){
  const terms=dashes.filter(d=>q.includes(d));
  if(terms.length===1&&!a.includes(terms[0])&&dashes.some(d=>a.includes(d)))return true;
 }
 return false;
}
