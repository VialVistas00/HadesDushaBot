import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {scopeQuestion} from './v3-evidence.js';
import {aspectQuestion} from './v3-aspect-compare.js';

export function archivedGateName(text){
 if(!archived(text)||scopeQuestion(text).game!==2||scopeQuestion(text).cross)return null;
 const q=text.normalize('NFKC').replace(/[\s「」“”《》?！!。，、:：]/g,'')
  .replace(/查群文件|群文件|查资料|查攻略|资料|请问|查一下|旧版本?|老版本|以前的|过时|抢先体验版?|历史版本|早期版本|ea版?|(?:哈迪斯|哈|hades)(?:二|2|ii)代?|二代/gi,'');
 if(/^(?:全部)?(?:双重祝福|祝福|双重)?前置/.test(q))return null;
 return q.match(/^(?:双重祝福|双重|祝福)?([一-龥]{2,10}?)(?:的)?(?:双重祝福|祝福)?前置(?:条件)?(?:是什么|有哪些|是啥|呢)?$/)?.[1]||null;
}

export function gateVersionFollowup(text,previous){
 const name=previous?.gateName;
 if(!name||!/^[一-龥]{2,10}$/.test(name)||text.length>24)return null;
 const match=text.normalize('NFKC').replace(/[\s?!。]/g,'').match(
  /^(?:那么|那|再)?(?:帮我)?(?:查一下|查查|查|看|换成)?(?:哈二|哈2|二代)?(现在|当前版本|现版本|新版|最新版|正式版|旧版|老版本|抢先体验版|EA版)(?:的)?(?:前置|前置条件)?(?:呢|啊|是什么|有哪些)?$/i);
 if(!match)return null;
 const old=archived(match[1]);
 return {name,old,query:old?'查群文件 哈二旧版'+name+'的前置':'哈2'+name+'双重祝福前置是什么'};
}

export function archived(text){
  return /旧版|老版本|以前的|过时|抢先体验|历史版本|早期版本|(?:^|[^a-z])ea(?:版|[^a-z]|$)/i.test(text);
}
export const digest=b=>createHash('sha256').update(b).digest('hex');

const game2Weapons=['女巫之杖','女巫杖','法杖','姊妹双刃','双刀','双刃','火把','火炬','暗影之炬','月石斧','斧头','头骨','骷髅','战衣','黑甲'];
export function currentAnswer(question){
  if(archived(question)||/截图|名人堂|战绩|群友|群里|实战案例/.test(question))return null;
  const scope=scopeQuestion(question);
  if(scope.cross)return null;
  const q=scope.query.replace(/\s+/g,'');
  const facts=(answer,tag,game=1)=>({answer,tag,intent:'verified',related:true,
    evidence:{grounded:true,chars:answer.length,game,retrieval:'local-source-review'}});
  if(scope.game!==2){
    if(/^(?:一代|请问|查一下|镜子|夜之圣镜|圣镜|天赋|的)*自信满满(?:的|是|要|需要|必须|只有|满血|才|有|吗|能|怎么|什么|如何|几级|时候|生效|效果|增伤|加成|多少|触发|血量|生命值|满级|条件|作用|高于|超过|80%|[?？])+$/u.test(q))
      return facts('【一代】夜之圣镜「自信满满」在生命值高于 80% 时生效，无需满血。正好 80% 不触发。每级增伤 5%，满级增伤 25%。','自信满满 夜之圣镜');
    if(/^(?:一代|请问|查一下|镜子|夜之圣镜|圣镜|天赋|的)*深渊之血(?:有|什么|的|效果|作用|减伤|减速|怎么|触发|多少|吗|满级|[?？])+$/u.test(q))
      return facts('【一代】「深渊之血」对体内嵌有血石的敌人生效，移动速度和造成的伤害每级都降低 6%，满级降低 30%。','深渊之血 夜之圣镜');
    if(/远古印记|远古标记|远古徽记|远古圣印|(?:尼克斯|倪克斯|卡俄斯|混沌).{0,15}(?:团聚|重聚|工单|黑暗|黑晶|见面|相聚)/.test(q)&&
       /花|价格|贵|成本|几个|多少钱|多少|怎么|如何|需要|黑暗|黑晶|8888|3142|[?？]/.test(q)){
      return facts('【一代】修复远古印记的工单要 3142 黑暗。先推进倪克斯和卡俄斯团聚的相关对话，触发关键对话的当轮不会立刻开放工单。','远古印记 工单');
    }
    if(/无赖之王|恶棍王|西西弗斯|西西弗|推石头/.test(q)&&/钻石|几钻|多少钱|工单|判决书|刑罚|撕毁|契约/.test(q))
      return facts('【一代】西西弗斯的「无赖之王的判决书」需要 4 颗钻石。先推进相关对话，去行政厅查看封存的契约，之后留意承包商的工单。','西西弗斯 工单');
    if(/冰神|得墨忒尔|德墨忒尔|得墨忒耳/.test(q)&&/第一次遇|首次|初遇|需要通关|要通关|通关.*遇|什么时候出现|怎么遇到|怎么见/.test(q)&&!/双重|祝福前置|搭配/.test(q))
      return facts('【一代】遇到冰神不要求先打赢最终首领。进过最终首领房间后，她才可能出现在后续的祝福候选里，并非下一间房必出。','冰神 初遇');
    if(/虚弱/.test(q)&&/减伤|百分之|多少|降低|减多少|50%|30%/.test(q)&&!/叠加|强化后|升级后|甜蜜投降/.test(q))
      return facts('【一代】虚弱的常规基础效果是让受影响的敌人造成的伤害降低 30%。这是敌人的伤害下降，不是玩家所有来源的固定减伤。','虚弱 基础减伤');
  }
  if(scope.game!==1){
    // Hades II TraitData_Duo.lua 793–845 and TraitData.lua 347–354.
    if(/灭世风暴/.test(q)&&!/镜子|契约|热度|攻击力|伤害数值/.test(q))
      return facts('【二代】当前游戏文本里没找到「灭世风暴」这个名称。现在的雷冰双重是「冰雹风暴」，冰封期间天雷会反复打击无法行动的敌人。前置每组选一项：\n雷神：雷霆打击、雷霆绝技、风暴之环、电掣奔行、离子汇流。\n冰神：冰霜打击、冰霜绝技、冰雪之环。\n满足后才有机会出现。','灭世风暴 冰雹风暴',2);
    const m=q.match(/^(?:请问|查一下|查|给我)?(?:攻略|资料|群文件)?(?:二代|哈迪斯|当前版本|新版|正式版|最新版本|的)*([^\s]{1,5}?)(?:的|形态|配装|攻略|bd|有哪些形态|有哪些|介绍一下|介绍|推荐形态|怎么选|[?？])*$/i);
    if(m&&game2Weapons.includes(m[1])){
      const ref=aspectQuestion('哈2'+m[1]+'有哪些形态');
      if(ref)return ref;
    }
  }
  return null;
}
export function revisedGuide(d){
  if(d.game!==1||d.obsolete||!['人物好感度与委托整理','新手开荒与武器伴偶解锁（1.0）','全人物满好感攻略（1.0）','新手开荒配装'].includes(d.title))return d;
  const text=d.text
    .replace(/8888(?=“黑晶”|黑暗)/g,'3142')
    .replace(/恶棍王的刑罚（10颗钻石）/g,'无赖之王的判决书（4颗钻石）')
    .replace(/十个钻石撕毁契约/g,'4颗钻石撕毁契约')
    .replace(/冰\/农神德墨忒尔：第一次通关后遇见/g,'冰神得墨忒尔：进过最终首领房间即可进入候选，不必先通关')
    .replace(/解锁至少五种武器的非初始形态/g,'解锁至少5个不同的非初始形态，不要求分属五种武器')
    .replace(/虚弱是降低怪物50%攻击/g,'虚弱通常使敌人造成的伤害降低30%');
  return text===d.text?d:{...d,text,corrected:true};
}

export function loadChecks(root){
  try{return JSON.parse(fs.readFileSync(path.join(root,'study-audit.json'),'utf8'))}
  catch{return null}
}
