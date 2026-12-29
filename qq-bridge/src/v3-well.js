import {scopeQuestion} from './v3-evidence.js';

// Base uses are encounter counters. Eligibility is separate from both
// the random draw and how the engine stacks a second copy.
const items={
 '库克罗普斯肉干':{line:19583,effect:'提高普攻伤害，基础持续6场战斗'},
 '奇美拉肉干':{line:19605,effect:'提高特攻伤害，基础持续6场战斗'},
 '普罗米修斯之石':{line:19921,effect:'增加1枚投弹用的血石，基础持续6场战斗'},
 '虚空捕网':{line:19733,effect:'开战时获得神力，基础持续6场战斗',condition:'先检查求援槽。需要已经装备求援，空槽时不会出现。'},
 '暗夜纺锤':{line:989,file:'ConsumableData.lua',effect:'立即增加1次冥界伴偶的使用次数',condition:'需要装备冥界伴偶，只有信物不够。'},
 '伊克西翁之光':{line:19964,effect:'在房间条件允许时确保前方出现混沌之门',condition:'需要已有首次拾取混沌祝福的对话记录，且游戏判定的房间深度必须小于32。达到32就不再符合条件。'}
};
const meat=['库克罗普斯肉干','奇美拉肉干'];
const encounterItems=new Set([...meat,'普罗米修斯之石','虚空捕网']);
function durationQuestion(s){
 if(/(?:先开井|已开井|打开井|开过井|打开过井|看过商品|没买).*(?:戴|装备|换上|换下|重算)/.test(s))return 'reopen';
 if(/买(?:完|了|后|过|下).*(?:再戴|才戴|补戴|再装备|再换上|换上)|追溯|补时/.test(s))return 'late';
 if(/(?:购买前|买前|还没买|先换下|先卸下).*(?:沙漏|信物|换下|卸下)/.test(s))return 'reopen';
 if(/卸下|摘掉|换下|换掉|取下|脱下/.test(s))return 'remove';
 if(/(?:商店|非战斗|非战斗房|空房|首领战|boss战|额外挑战|宝藏挑战|战斗|房间).*(?:扣|消耗|算吗|算不算|呢)|怎么算场次/i.test(s))return 'encounter';
 return null;
}
const timingModes=new Set(['reopen','late','remove','encounter']);
export function wellSource(name,mode){
 const item=items[name];
 if(mode==='encounter')return '一代 RoomManager.lua 第 3560 行起排除非战斗遭遇，第 3599 行检查主遭遇，第 3617 至 3625 行扣减战斗类商品的剩余场次。';
 if(timingModes.has(mode))return '一代 StoreScripts.lua 第 596、618、770 行处理开井和重开时的商品时长，第 835 至 868 行把已计算的效果交给角色。骨头沙漏适用清单见 TraitData.lua 第 17321 行。';
 if(!item)return null;
 if(mode==='glass')return '一代 TraitData.lua 第 17300 行起是骨头沙漏的等级倍率，第 17321 行起列出适用物品和基础加成。StoreScripts.lua 第 770 行起计算商品持续时间。';
 if(mode==='stack')return '一代 TraitData.lua 第 '+item.line+' 行起是物品配置。TraitScripts.lua 第 862 行起添加独立效果，RoomManager.lua 第 3617 行起分别扣减剩余场次。'+(meat.includes(name)?'增伤计算见 Combat.lua 第 402、488、567 行。':'');
 return '一代 '+(item.file||'TraitData.lua')+' 第 '+item.line+' 行起是'+name+'的配置。StoreScripts.lua 第 26 至 46 行筛选候选，第 266 行起处理重掷。';
}
export function wellAnswer(question,previous){
 const {game,cross}=scopeQuestion(question);
 if(game===2||cross||question.length>65||/视频|截图|攻略|群友|二代|模组|价格|概率|掉率|多少钱|几块钱|骰子|重掷费用/i.test(question))return null;
 const s=question.normalize('NFKC').replace(/[\s?？!！。，,]/g,'');
 const context=previous?.wellItem||previous?.rerollMenu==='卡戎之井';
 const prompt=previous?.wellItem==='肉干';
 const names=Object.keys(items).filter(name=>s.includes(name));
 if(names.length>1||(!names.length&&/肉干/.test(s)&&/普攻/.test(s)&&/特攻/.test(s)))return null;
 let name=names[0];
 if(!name&&/肉干/.test(s))name=/普攻/.test(s)?meat[0]:/特攻/.test(s)?meat[1]:'肉干';
 if(prompt&&/^(?:那)?(?:普攻|特攻)(?:的|那个|那种|那款)?$/.test(s))name=s.includes('普攻')?meat[0]:meat[1];
 const glass=/骨头沙漏|沙漏|卡戎信物/.test(s);
 const timing=durationQuestion(s);
 const timeFollow=previous?.wellItem&&/^(?:那|那么)?(?:买完|买了|买后|先开井|换区后|离开区域|过商店|额外挑战|宝藏挑战|首领战|非战斗房|boss战|再戴|换下|卸下|摘掉|怎么算场次)(?:再戴|才戴|换下来|换下|来|会扣次数|会扣场次|也算|算|也扣|有用|会缩短|会失效|补时|骨头沙漏|沙漏|会|还|吗|呢|啊)*$/i.test(s);
 if(!name&&timing&&timeFollow)name=previous.wellItem;
 if(!name&&timing&&glass&&timing!=='encounter')name='骨头沙漏';
 const stack=/叠加|叠起来|能叠|续时|续期|刷新时间|翻倍|买两份|买两次|变成(?:12|十二)场/.test(s);
 const brief=context&&/^(?:那|那么)?(?:重复买|买两次|再买|买两份|带|装备|拿|用|换上)?(?:能|可以|会不会|会)?(?:叠加|叠起来|续时|续期|翻倍|变成(?:12|十二)场|(?:满级)?(?:骨头沙漏|沙漏|卡戎信物))(?:后|能持续几场|加多少|呢|吗)?$/.test(s);
 if(!name&&brief)name=previous.wellItem;
 const follow=context&&/^(?:那|那么)?(?:买过的?|买了)?(?:还能|能不能|会不会|可以)?(?:再买|重复买|再刷到|刷回来|重复出现|持续几场|有什么条件|为什么刷不到)(?:吗|呢)?$/.test(s);
 if(!name&&follow)name=previous.wellItem;
 if(!name)return null;
 const short=context&&s.replace(/^(?:那么|那)/,'').replace(/呢$/,'')===name;
 const mode=timing|| (glass?'glass':stack?'stack':(short||prompt)&&previous?.wellMode||'item');
 if(mode==='item'&&!short&&!follow&&!(prompt&&/普攻|特攻/.test(s))&&!/刷|重掷|重投|再买|重复|再出现|条件|前提|前置|几场|持续多久|买不到|不出/.test(s))return null;
 if(name==='肉干')return {intent:'verified',tag:'卡戎之井',wellItem:name,wellMode:mode,gap:'你问的是加普攻的库克罗普斯肉干，还是加特攻的奇美拉肉干？'};
 const item=items[name];
 if(timingModes.has(mode)){
  let body;
  if(name!=='骨头沙漏'&&!encounterItems.has(name))body='骨头沙漏不延长'+name+'的效果。'+item.effect+'。';
  else if(mode==='encounter'){
   if(!item)return null;
   body='按主战斗结算计次。商店等非战斗房不扣，首领战作为主遭遇结束时扣1场。同房间的额外挑战不会再扣一次。';
  }else if(mode==='reopen')body='只开过井、还没买时，若能在同一房间换信物，换好后重新打开井，未购买的适用商品会按当前信物重算时长。买前换下沙漏就没有加成。';
  else if(mode==='late')body='买完再戴骨头沙漏不会给已买的物品补时。想多用几场，先戴好沙漏，再打开井购买适用商品。';
  else body='买完后换下骨头沙漏，已经加上的持续时间不会缩短。之后新买的物品按当时装备的信物计算。';
  const answer='【一代】卡戎之井 · '+name+'\n'+body;
  return {intent:'verified',tag:name,wellItem:name,wellMode:mode,answer,related:true,
   evidence:{grounded:true,game:1,chars:answer.length,retrieval:'well-item'}};
 }
 if(!item)return null;
 const repeat=item.file?'满足购买条件后仍可能再次出现。':'配置里没有单件持有上限，符合条件时仍可能再次刷到。';
 let body=name+item.effect+'。'+(item.condition||'')+repeat+'重掷不保证出现。';
 if(mode==='glass'){
  body=item.file||name==='伊克西翁之光'?'骨头沙漏不延长'+name+'的效果。'+item.effect+'。':
   '购买时装备骨头沙漏，1、2、3星分别延长4、6、8场战斗。'+name+'基础6场，对应共10场、12场、14场。';
 }else if(mode==='stack'){
  if(meat.includes(name)){
   const attack=name===meat[0]?'普攻':'特攻',bonus=name===meat[0]?30:40;
   body=attack+'增伤每份+'+bonus+'%，两份同时生效时合计+'+(2*bonus)+'%。两份各自倒计时，基础各6场战斗，不会接成12场。';
  }else if(name==='虚空捕网'){
   body='单份基础开场神力为15点。多份按各自效果计入开场神力，配置还有同类修正，不能直接按两份翻倍估算。每份基础持续6场战斗。';
  }else if(name==='普罗米修斯之石'){
   body='每份增加1枚投弹用的血石，两份重叠时共增加2枚。每份各自计算6场战斗。';
  }else return null;
 }
 const answer='【一代】卡戎之井 · '+name+'\n'+body;
 return {intent:'verified',tag:name,wellItem:name,wellMode:mode,answer,related:true,
  evidence:{grounded:true,game:1,chars:answer.length,retrieval:'well-item'}};
}
