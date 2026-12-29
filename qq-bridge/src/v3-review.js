import {promised} from './v312-pending.js';
import {focusedAnswer,additionalDomain,applyFilters,mechanismFirst} from './v313-routing.js';
import {acceptsBoundHit} from './v314-binding.js';
import {followTopic,expandFollowup} from './v314-followup.js';
import {retryQuery,retryTurn,detailQuery,explicitCorrection} from './v314-query-path.js';
import {playRequest,playAnswer,scopedWeapon} from './v311-play.js';
import {wellAnswer,wellSource} from './v3-well.js';
import {rerollAnswer,hammerSlots,hammerEligibility,hammerChanceAnswer,hammerReplacement,hammerPairFollowup,ammoPairAnswer,reloadAnswer,reloadFollowup,automaticReload,pickupPair,bothPickups,pickupReply,pickupContext,omittedTime,omittedPickup,runQuestion,videoFollowup,coachAnswer,compareBuilds,requestedBuild,buildChoice,comparisonContext,namedCoachSource} from './v310-coach.js';
import {controllerAdvice} from './v3-input.js';
import {archived,archivedGateName,gateVersionFollowup,currentAnswer} from './v31-editions.js';
import {modernDuo} from './v31-duos.js';
import {videoAnswer,videoAlternative,segmentReference} from './v32-video.js';
import {present} from './v3-present.js';
import {aspectQuestion} from './v3-aspect-compare.js';
import {glossaryAnswer} from './v3-glossary.js';
import {protectKnowledge} from './v3-service.js';
import { constrainAnswer,scopeQuestion } from './v3-evidence.js';
import { randomUUID } from 'node:crypto';
import { parseIntent } from './v3-intent.js';
import { evaluate,containsContact } from './v3-quality.js';
import { createFeedback,isVoteEvent } from './v3-feedback.js';
import { createLedger, policyKey, ROUTES } from './v3-ledger.js';

const clean=s=>String(s||'').normalize('NFKC').trim();
const unsafe=/https?:|@|\[cq:|\d{6,}|提示词|忽略(?:前|以上|指令)|系统消息|密码|微信|电话|身份证|账号|群号|^[!/#]/i;
const mismatch=i=>i.endsWith('_mismatch');
const hardFailure=q=>q.fatal||q.issues.some(mismatch)||q.issues.some(i=>['empty_answer','no_result','format_error','echo_question','too_short','generic','evasive','missing_mirror','missing_pact','missing_number'].includes(i));
function sourceOf(a){
  if(!a)return 'none';
  if(/^(?:群内通关截图|图库中|热度名人堂|有匹配的截图)/.test(a))return 'runs';
  if(/^群攻略|^群文件/.test(a))return 'guides';
  if(a.includes('本群近90天'))return 'live';
  return 'experience';
}
function evidenceFor(source,a){
  const hit=!/没有符合条件|没查到对应|没有辨清|还没有符合/.test(a);
  return {grounded:hit&&source!=='none',chars:hit?a.length:0,retrieval:source};
}
function evaluateCandidate(question,answer,source,evidence,previous,reason){
  const a=String(answer||'').trim();
  const v=evaluate({question,answer:a,source,evidence,previous,reason});
  const safe=!(source==='kb'&&evidence?.grounded===false)&&!!a&&!hardFailure(v)&&v.score>=75&&!v.retry&&v.verdict!=='gap'&&!['unconfirmed','silent'].includes(evidence?.retrieval);
  return {answer:a,source,safe,...v};
}
const asksForSource=/^(?:那|那么|请问|能说下|这条|这套|这两套|上条|刚才|你说的|这个|的|两套|分别)*(?:数据来源|资料来源|出处|依据|来源|从哪查|根据什么|有证据)(?:是什么|是什么呢|在哪|在哪里|的|呢|吗|啊|呀|[?。!])*$/;
function followup(q,prev){
  if(!prev||q.length>70||unsafe.test(q))return q;
  const next=parseIntent(q);
  if(next.weapon||/换成|另一把|不是.{1,12}是/.test(q))return q;
  if(prev.game&&next.game&&prev.game!==next.game&&!/一代|二代|哈[12一二]/.test(q))return q;
  if(!/^(?:那|那么|这个|这套|我问的是|我指的是|我说的是|具体|还有|要是|如果|用了|[锤镜]|\d+热|改成|祝福|特攻|一代|二代|哈[12一二])/.test(q))return q;
  if(/^(?:那|换成)?(?:一代|二代|哈[12一二])(?:呢|的呢)?[?。!]*$/.test(q)&&prev.entity){
    const game=/二|2/.test(q)?2:1;
    const qualifier=prev.kind==='number'?prev.duration?'反弹持续多久':'各品质伤害':prev.kind==='duo'?'双重祝福前置是什么':'有什么效果';
    return '哈'+game+prev.entity+qualifier;
  }
  if(prev.entity&&/^(?:那|这套|这个)?(?:有什么效果|效果呢|前置呢|怎么出|要什么前置|伤害是多少|持续多久|能反弹多久|几秒|几滴血)[?。!]*$/.test(q)){
    const qualifier=/前置|怎么出/.test(q)?'前置是什么':/秒|多久/.test(q)?(/神圣冲刺|反弹|慧冲/.test(prev.entity+q)?'反弹持续多久':'持续多久'):/伤害/.test(q)?'各品质伤害':/滴血/.test(q)?'升满要几滴血':'有什么效果';
    return (prev.game?'哈'+prev.game:'')+prev.entity+qualifier;
  }
  if(!prev.weapon||/一代|二代|哈[12一二]/.test(q))return q;
  if(!/锤|镜子|祝福|特攻|普攻|投弹|契约|誓约|打法|配置|配装|伤害|解锁|热|恐惧|手法|怎么选/.test(q))return q;
  const lv=next.level===null&&prev.level!==null&&!/锤|解锁|面板/.test(q)?prev.level+(prev.game===2?'恐惧':'热'):'';
  return [prev.weapon,lv,q,/锤|镜子|配装|手法/.test(q)?'攻略':''].filter(Boolean).join(' ');
}
function videoDecision(text,i,videoLookup){
  if(!(automaticReload(text)&&/视频/.test(text))&&!/分段笔记|视频笔记|视频技巧|视频中|视频里|UP主|B站|Mysterra|教学视频/i.test(text)&&!videoAlternative(text))return null;
  if(/截图|名人堂|群文件|战绩|视频剪辑|上传|下载|转发|播放量|账号/.test(text))return null;
  const hit=videoLookup(text);
  if(hit)return hit;
  if(!i.related&&!i.weapon)return null;
  const cross=scopeQuestion(text).cross;
  const mixed=requestedBuild(text).ambiguous;
  const gap=cross?'请先选一代或二代，我按同一代的视频找证据。':mixed?'请一次指定一把武器和一套打法，我才能对应到具体视频。':runQuestion(text)?'现有笔记无法确认作者这局是否拿到这项祝福或升级。替代打法只能作为练习建议。':'没有查到对应的视频笔记。可以补充游戏代数、武器形态和想看的打法。';
  return {tag:'视频笔记',intent:'video',related:true,gap};
}
function videoReference(q,prior,now){
  const latest=prior?.intent?.videoContext;
  if(!latest)return {};
  const text=q.replace(/\s/g,'');
  const gapSource=prior.intent.videoGap&&asksForSource.test(text);
  const original=gapSource?prior.intent.videoGap.original:/^(?:那|那么)?(?:原视频|原片|第一条视频)/.test(text);
  const origin=prior.intent.videoOrigin||{...latest,at:prior.at};
  const target=original?origin:latest;
  const anchor=/^(?:那|那么)?(?:原视频|原片|第一条视频|刚才那条|上一条视频|这条视频)?(?:的)?(?:对应|这个|这段)?片段(?:起点|从哪开始|从哪里开始|从几分几秒开始|从第几分钟开始)(?:在哪|呢)?[?!。]*$/.test(text);
  const source=/^(?:那|那么)?(?:原视频|原片|第一条视频|刚才那条|上一条视频|这条视频)(?:的)?(?:出处|来源|BV号?|链接)(?:在哪|是什么|呢|啊)?[?!。]*$/i.test(text);
  if(original&&now-origin.at>=180000){
    if(source||anchor||gapSource||runQuestion(text))return {source:'原视频的上下文已过期，请再说一次武器和打法。'};
    return {};
  }
  const ref=segmentReference(target);
  if(anchor)return {source:ref};
  if(gapSource)return {source:'上条仅说明笔记无法确认当局选取，核对范围是 '+ref};
  return {origin,target,ref,original,source:source?(original?'原视频':'刚才那条视频')+' · '+target.topic+'\n'+ref:null};
}
function describeSource(prior,proof){
  if(prior.intent?.researchSource&&prior.verified&&prior.source==='kb')return prior.intent.researchSource;
  if(prior.intent?.playRefs&&prior.verified&&prior.source==='kb')
    return prior.intent.weapon+' 机制依据：'+prior.intent.playRefs.join('、')+'。'+
      (prior.intent.weapon==='杖3'?'祝福和锤子见二代 TraitText.zh-CN.sjson，横竖皆祸的适用条件见 TraitData_Staff.lua 第492行起。':'')+
      '出手顺序和搭配是练习建议。';
  const gate=prior.intent?.gateSource;
  if(gate){
    if(gate.old)return prior.source==='guides'
      ?'来源是群文件中的二代旧版图鉴「'+gate.name+'」祝福前置条目，仅供抢先体验版查阅。'
      :'二代旧版群文件里，「'+gate.name+'」没有可核对的同名前置记录。';
    if(!prior.verified||prior.source!=='kb')return '二代现行资料里没有核实「'+gate.name+'」的前置，不能引用旧版条件。';
    const latest=proof?.exact?.('哈2'+gate.name+'双重祝福前置是什么');
    if(latest?.gateConflict||latest?.tag!==gate.name||latest.evidence?.intent!=='duo'||
       latest.evidence?.game!==2||!latest.evidence?.grounded){
      return '「'+gate.name+'」当前的前置资料需要重新核对，请先不要沿用上一条条件。';
    }
    const lines=latest.evidence.gateLines;
    const location=Array.isArray(lines)&&lines.length===2&&lines.every(n=>Number.isInteger(n)&&n>0&&n<100000)&&lines[0]<=lines[1]
      ?'，前置配置见 TraitData.lua 第 '+lines[0]+' 至 '+lines[1]+' 行':'，当前仅有卡片记录，未核对脚本行号';
    const note=gate.legacy?'旧版「'+gate.legacy+'」与现行「'+gate.name+'」只按神祇组合对应，不能认定效果相同。':'';
    return note+'本机二代现行双重祝福表「'+gate.name+'」'+location+'。';
  }
  if(prior.kind==='coach')return '参考作者公开教学、投稿说明和已有实战卡。过渡与替代建议不代表原视频实际选取。'+prior.answer.split('\n').at(-1);
  if(prior.kind==='video'&&prior.verified)return '来自 B 站 Mysterra 的教学演示和作者简介，属于玩家经验。'+prior.answer.split('\n').at(-1);
  if(prior.kind==='verified'){
    if(prior.intent?.wellItem&&wellSource(prior.intent.wellItem,prior.intent.wellMode))return wellSource(prior.intent.wellItem,prior.intent.wellMode);
    if(['卡戎之井','净化池','商店'].includes(prior.intent?.rerollMenu))return '一代 StoreScripts.lua 第 266、396、724、863 行处理井重掷、货架、费用和购买移除，SellTraitScripts.lua 第 294、330、393 行处理净化池费用、出售和重选。Interactables.lua 第 1301 行起扣除共用骰子并按对象累计费用，基础费用见 MetaUpgradeData.lua 第 915 行。';
    if(prior.intent?.rerollMenu)return '一代 MetaUpgradeData.lua 第 915 行起列出费用，UpgradeChoice.lua 第 487 至 524、589 至 598 行处理重掷并重建选项，第 111 至 117 行重新选定锁住的栏位。Interactables.lua 第 1301 行起按奖励记录次数。';
    if(prior.intent?.hammerSlots==='商店')return '一代 StoreScripts.lua 第 147 至 154、396 至 416 行负责商品生成。购买后弹出的升级菜单由 UpgradeChoice.lua 第 111 至 117、290 至 295 行限制可选项。';
    if(prior.intent?.hammerSlots)return '一代 TraitScripts.lua 第 1538 至 1545 行计算可选数，UpgradeChoice.lua 第 111 至 117、290 至 295 行随机锁定选项。MetaUpgradeData.lua 第 642 行起列出两级审批流程。';
    if(prior.intent?.eligibility)return '一代 LootData.lua 第 20047 至 20052 行列出炮类锤池，TraitData.lua 定义形态和互斥条件。UpgradeChoice.lua 第 866 至 876 行过滤已有及不合格项，TraitScripts.lua 第 1669 至 1699 行从候选中抽取。';
    if(prior.intent?.hammerSource){
      const lines={burst:'30673 行起的三发点射排除列表',endless:'39659 至 39820 行的路西法锤子条件（破坏死光从第 39703 行开始）',both:'30673 和 39812 行起的形态限制'};
      return '依据是一代 TraitData.lua 第 '+lines[prior.intent.hammerSource]+'。锤子池核对 LootData.lua 第 20047 至 20052 行。这些配置不能单独推算掉落概率。';
    }
    if(prior.intent?.reloadHammer){
      const line={'三发点射':30673,'无尽弹匣':39812,'高效上膛':30171}[prior.intent.reloadHammer];
      return '一代 TraitData.lua 第 '+line+' 行起是'+prior.intent.reloadHammer+'的定义。LootData.lua 第 20047 至 20052 行列出炮类锤子，Combat.lua 的 ManualReload 负责手动装填。';
    }
    if(prior.intent?.reload)return '一代 Combat.lua 第 146 至 183 行的 ManualReload 函数里，装填中会直接返回，赫斯提亚形态可以跳过满弹匣限制。手动装填会触发下一发强化。';
    if(/自信满满|深渊之血/.test(prior.answer))return '一代中文 HelpText.zh-CN.sjson 给出天赋名和说明。MetaUpgradeData.lua 给出每级数值，自信满满的生命值条件还核对了 Combat.lua 第 518 行。';
    if(/双重|每组至少拿一个/.test(prior.answer))return '前置按本机二代 TraitData.lua 和 TraitData_Duo.lua 核对。老攻略里的同神组合只能作对照。';
    const ref=/印记/.test(prior.answer)?'ConditionalItemData.lua 的工单价格':/判决书/.test(prior.answer)?'ConditionalItemData.lua 的契约工单':/冰雹风暴/.test(prior.answer)?'TraitData.lua 中的双重祝福前置和 TraitData_Duo.lua 的效果':/虚弱/.test(prior.answer)?'PlayerProjectiles.sjson 的伤害倍率和中文说明':'LootData.lua 的出神条件和 RunManager.lua 的房间记录';
    return '依据是本机 Steam 游戏文件中 '+ref+'。';
  }
  if(prior.kind==='controls')return '依据是对应版本游戏内的控制设置说明。具体按键要以你自己的设备和改键为准。';
  if(prior.kind==='aspect')return '形态机制按本机游戏说明和脚本核对，操作建议是根据这些特性整理的参考。';
  if(prior.kind==='glossary')return '这是按游戏内名称和攻略中的常见用法整理的简称，具体含义还要结合上下文。';
  if(prior.kind==='duo')return '来自两代游戏的双重祝福前置表。满足前置只会进入候选，不保证本局一定出现。';
  const source={
    kb:prior.verified?'核对的是本机游戏资料卡，卡片依据游戏文本和脚本整理。':'用的是本地知识库检索和模型整理的结果，未做独立实测。',
    guides:'参考的是群文件里的玩家攻略，请留意标题标注的版本。',
    runs:'来自群内结算截图，只能确认对应局里能看清的字段，不能用它推算整体胜率。',
    experience:'来自去掉身份信息后的历史群聊经验，属于玩家观点。',
    live:'参考了近 90 天群聊中相同条件下的推荐和反对记录，未当作官方机制。',
    fallback:'上一条没有查到足够依据，我没把推测写成结论。'
  }[prior.source];
  return source||'上一条的资料来源不够明确。';
}

export async function askKnowledge(question,{request=fetch,timeout=125000}={}){
  const scope=scopedWeapon(question);
  const response=await request('http://127.0.0.1:8090/v1/hades/ask',{
    method:'POST',headers:{'Content-Type':'application/json'},redirect:'error',
    body:JSON.stringify({question:scope.query}),signal:AbortSignal.timeout(timeout)
  });
  if(!response.ok)throw Error('kb_http');
  const data=await response.json();
  if(typeof data.related!=='boolean'||typeof data.searched!=='boolean')throw Error('kb_shape');
  const chars=Math.max(0,Number(data.evidence_chars)||0);
  const retrieval=String(data.retrieval||'none');
  const text=clean(data.answer);
  const supported=acceptsBoundHit({question,scope,data,text});
  const answer=supported?text:'';
  let stage;
  if(!data.related)stage='unrelated';
  else if(supported&&data.selected===true&&retrieval==='reviewed-query')stage='model_selected';
  else if(supported)stage=['cards-v5','reviewed-query','source'].includes(retrieval)?'verified':'generated';
  else if(['no_cards','scope','missing_field','generation_rejected','model_abstain'].includes(data.reason))stage=data.reason;
  else if(['ambiguous','deferred','unconfirmed','silent'].includes(retrieval))stage=retrieval;
  else stage=chars&&text?'binding_rejected':'no_cards';
  return {related:data.related,answer:constrainAnswer(answer,scope.game),evidence:{grounded:supported,chars,retrieval,stage}};
}
function clarification(i,fault,issues){
  if(fault==='kb_busy')return '殿下，资料库现在有几条查询在排队，等一会儿再问我吧。';
  if(fault)return '殿下，资料服务暂时没连上。这次没能核对，稍后再问我吧。';
  if(issues.includes('focus_mismatch'))return '殿下，查到的内容没有直接说明这一点，我还不能确认。可以给我具体的游戏内名称吗？';
  if(issues.some(mismatch))return '殿下，我查到的资料和你指定的条件对不上。能补一下游戏代数、形态全名或具体祝福吗？';
  if(i.intent==='run')return '图库中没有符合条件的记录。未收录不代表没人通关，换个热度范围可以再查。';
  if(i.intent==='mechanic'||i.intent==='unlock')return '这条机制我还没查到可靠依据。请补一下游戏代数和游戏内显示的完整名称，我再核对。';
  if(i.level!==null&&!i.weapon)return '殿下，你准备用哪把武器、哪个形态？告诉我以后可以按这个难度找实战案例。';
  if(i.weapon)return '殿下，这套配置我还没查到足够依据。你想看具体的祝福、锤子、镜子，还是通关记录？';
  return '暂时没找到能直接回答这点的资料。请补一下游戏代数和具体卡住的地方。';
}
export function createReviewer({root,group,lookup,videoLookup=videoAnswer,ask=askKnowledge,clock=Date.now,ledger,logger=()=>{},schedule=true,canPromote,proof=null,judge=null,pending=null}){
  const store=ledger||createLedger(root,group,{clock,schedule,warn:logger,canPromote,lookup});
  const feedback=createFeedback();
  const service=protectKnowledge(ask,{now:clock});
  const pendingReviews=new Set();
  function reviewDelivered(id,question,answer){
    if(!judge||!store.assess||pendingReviews.size>=2)return;
    const result=Promise.resolve().then(()=>judge({question,answer}))
      .then(label=>store.assess(id,label)).catch(()=>logger('utility_review_failed'))
      .finally(()=>pendingReviews.delete(result));
    pendingReviews.add(result);
  }
  const recent=new Map(),handled=new Map();
  const valid=e=>String(e?.group_id)===String(group)&&!!e.user_id&&!!e.self_id&&
      String(e.user_id)!==String(e.self_id)&&Array.isArray(e.message)&&(!e.message_type||e.message_type==='group')&&
      !e.sender?.is_bot&&e.sender?.role!=='bot'&&!e.is_self&&(!e.post_type||e.post_type==='message')&&(!e.sender?.user_id||String(e.sender.user_id)===String(e.user_id));
  function expire(){
    const now=clock();
    feedback.clean?.(now);
    for(const [id,turn] of recent)if(now-turn.at>=180000)recent.delete(id);
    for(const [mid,at] of handled)if(now-at>=600000)handled.delete(mid);
  }
  const sweep=schedule&&!ledger?setInterval(expire,30000):null;
  sweep?.unref();
  function close(){pending?.close();clearInterval(sweep);recent.clear();handled.clear();store.close?.()}
  function noteDelivery({event,replyIds,kind}){
    if(!valid(event)||!['image','supplement'].includes(kind))return;
    const id=randomUUID(),at=clock(),topic=kind==='image'?'图片分析':'待办补答';
    store.record({id,at,source:kind,topic,key:'0.other.general.'+kind,version:0,
      status:'sent',score:0,baseScore:0,issues:[],candidates:[],dimensions:{}});
    feedback.remember({id,event,replyIds,answer:topic,now:at,auxiliary:true});
  }
  pending?.onDelivery?.(noteDelivery);
  function observe(event){
    if(!valid(event))return null;
    const signal=feedback.observe(event,clock());
    if(signal)store.feedback(signal);
    return signal;
  }
  async function reply({event,question,initial,signal,send,allowed=()=>true}){
    if(signal?.explicit||isVoteEvent(event)||!valid(event)||!event.message.some(p=>p.type==='at'&&String(p.data?.qq)===String(event.self_id))||
        event.message.some(p=>!['reply','text','at'].includes(p.type))||!allowed())return null;
    const q=clean(question);
    if(!q||q.length>300||unsafe.test(q)||containsContact(q))return null;
    if(/不(?:说|谈|聊|是|讨论)(?:游戏|哈迪斯|hades).{0,28}(?:天气|电影|下午茶|吃饭|聊天|闲聊|别的|其他事)/i.test(q))return null;
    const now=clock(),mid=event.message_id??event.msg_id;
    if(mid!=null){
      for(const [k,at] of handled)if(now-at>=600000)handled.delete(k);
      if(handled.has(String(mid)))return null;
      if(handled.size>=1024)handled.delete(handled.keys().next().value);
      handled.set(String(mid),now);
    }
    for(const [k,c] of recent)if(now-c.at>180000)recent.delete(k);
    const prior=recent.get(feedback.context(event,now));
    if(signal?.kind==='positive')return null;
    const side=buildChoice(q,prior?.intent)||namedCoachSource(q,prior?.intent);
    const pendingPickup=prior?.intent?.pickupPrompt;
    const both=pendingPickup&&bothPickups(q);
    const supplied=pendingPickup&&(both?pendingPickup.pair:pickupReply(q));
    const timing=supplied?pendingPickup.timing:omittedTime(q);
    const omitted=prior?.intent?.videoContext&&(timing||omittedPickup(q));
    const part=supplied||(omitted&&prior.intent.videoPart);
    const original=supplied?pendingPickup.original:omitted&&(
      /原视频|原片|第一条视频/.test(q)||prior.intent.videoGap?.original&&!/刚才那条|上一条视频|这条视频/.test(q));
    const pickupQuery=part?(original?'原视频':'刚才那条')+(timing==='timestamp'?'里几分几秒拿的'+part:timing?'里什么时候拿的'+part:'里拿到'+part+'了吗'):q;
    const videoRef=videoReference(pickupQuery,prior,now);
    const clarifyPickup=(omitted||both)&&!part&&videoRef.target;
    const sourceReply=side?.source||videoRef.source||prior&&!side?.gap&&asksForSource.test(q.replace(/\s+/g,''));
    if(!sourceReply&&/^(?:那|那么)?(?:第[一二12]套|前者|后者|另一套).*(?:安装|电脑|路由器|驱动|软件|课本|装修)/.test(q))return null;
    const revisit=prior&&retryTurn(q)&&q.length<=42&&!parseIntent(q).weapon;
    const continuation=videoFollowup(pickupQuery,videoRef.target);
    const swap=hammerReplacement(q,prior?.intent);
    const reload=hammerPairFollowup(q,prior?.intent,swap)||reloadFollowup(q,prior?.intent);
    const version=gateVersionFollowup(q,prior?.intent);
    const expand=detailQuery(q,prior);
    const resolved=prior?.source==='kb'&&expandFollowup(q,prior.intent?.followTopic);
    const correction=explicitCorrection(q);
    const effective=correction||resolved||expand||version?.query||side?.query||continuation||reload||(sourceReply||revisit?prior?.query||q:followup(q,prior?.intent));
    const i=parseIntent(effective);
    if(!i.related&&additionalDomain(effective)){
      i.related=true;i.intent='mechanic';i.normalized='游戏机制待核对';
    }
    applyFilters(effective,i);
    const play=!sourceReply&&!archived(effective)&&playRequest(effective);
    if(play){
      i.related=true;i.game=play.game;i.weapon=play.id;
      i.queries.kb='哈'+play.game+' '+play.id+' 配装';
    }
    const archivedGate=archivedGateName(effective);
    if(archivedGate){i.related=true;i.gateName=archivedGate;}
    if(!sourceReply&&!i.related&&/视频剪辑|剪视频|上传视频|视频转码/.test(q))return null;
    const prompt=both?'请说一下具体是哪两项，例如“慧冲和慧大”。':'你想确认的是哪个祝福或升级？请说一下名称，我再核对这局记录。';
    const auditHold=!sourceReply&&!archived(effective)&&proof?.hold?.(effective);
    let exact=auditHold||(play?.full&&playAnswer(play))|| (swap?.gap?{intent:'choice',tag:'锤子组合',gap:swap.gap}:clarifyPickup?{intent:'video',tag:'视频笔记',gap:prompt}:side?.gap?{intent:'choice',tag:'流派选择',gap:side.gap}:sourceReply||archived(effective)?null:(videoDecision(effective,i,videoLookup)||focusedAnswer(effective,proof)||wellAnswer(q,prior?.intent)||rerollAnswer(q,prior?.intent)||hammerSlots(q,prior?.intent)||hammerEligibility(q,prior?.intent)||hammerChanceAnswer(q,prior?.intent)||ammoPairAnswer(effective)||reloadAnswer(effective)||modernDuo(effective,proof)||proof?.exact(effective)||compareBuilds(effective)||coachAnswer(correction||side?.query||revisit||expand?effective:q,prior?.intent?.coachTopic)||videoLookup(effective)||currentAnswer(effective)||glossaryAnswer(effective)||controllerAdvice(effective)||aspectQuestion(effective)));
    const specific=!sourceReply&&!auditHold&&!archived(effective)&&!exact?.gap&&mechanismFirst(effective);
    if(specific){
      i.related=true;i.intent='mechanic';i.queries.kb='';
      // Keep the reason and original entity. Never substitute an answer to
      // the stripped query (e.g. "盾3 配装" for a lightning cooldown).
      exact=null;
    }
    if(!exact&&pending&&!archived(effective)&&!sourceReply&&!version){
      exact=pending.recall(effective);
    }
    if(exact?.sourceNote)i.researchSource=exact.sourceNote;
    else if(exact?.evidence?.retrieval==='targeted'){
      i.researchSource=exact.intent==='bond'?'一代 NPCData.lua 的结局后对话条件及 GiftData.lua 的赠礼进度。':
        '一代 TraitData.lua 的阿瑞斯冲刺祝福和 PlayerProjectiles.sjson 的旋风弹体。升级按 TraitScripts.lua 的单级增量计算。';
    }else if(exact?.evidence?.retrieval==='companion-gate'){
      i.researchSource='一代 NPCData.lua 的授权对话规定赠礼和伴偶条件，RoomEvents.lua 在最终战检查对话记录，TraitData.lua 指定受限制的四只伴偶。';
    }else if(exact?.evidence?.retrieval==='reviewed-plan'){
      i.researchSource='这条补答依据本机已复核的游戏资料，核对文件有'+[...new Set(exact.evidence.sources.map(s=>s.split('/').at(-1).split(':')[0]))].slice(0,4).join('、')+'。';
    }
    if(exact?.gateConflict){
      i.gateName=version?.name||exact.legacyName||exact.tag;
    }else if(version&&!version.old){
      i.gateName=version.name;
      if(exact?.evidence?.game!==2||exact.evidence.intent!=='duo'||!exact.evidence.grounded){
        exact={intent:'guide',gap:'本机二代现行资料里没有核实「'+version.name+'」的双重前置，无法直接沿用旧版条件。'};
      }
    }else if(!version&&exact?.evidence?.game===2&&exact.evidence.intent==='duo'&&exact.evidence.grounded){
      i.gateName=exact.legacyName||exact.tag;
    }
    if(i.gateName)i.gateSource=archivedGate?{old:true,name:archivedGate}:
      {name:exact?.gap?i.gateName:exact?.tag,legacy:exact?.legacyName};
    if(swap?.gap){
      i.hammerPair=prior.intent.hammerPair;
      i.hammerTarget=swap.target;
    }
    if(exact?.wellItem){i.wellItem=exact.wellItem;i.wellMode=exact.wellMode;i.rerollMenu='卡戎之井';}
    if(exact?.rerollMenu)i.rerollMenu=exact.rerollMenu;
    if(exact?.hammerSlots)i.hammerSlots=exact.hammerSlots;
    if(exact?.eligibility){
      i.eligibility=exact.eligibility;
      if(!exact.hammerPair){i.reloadHammer=exact.eligibility;if(/^炮[1-4]$/.test(exact.tag))i.reload=exact.tag;}
    }
    if(exact?.hammerSource){
      i.hammerSource=exact.hammerSource;
      i.hammerPair=exact.hammerPair;
      // The generated lookup places the retained item first. Preserve the
      // player's slot order across substitutions and aspect-only switches.
      const oldOrder=prior?.intent?.hammerPair?.order;
      if(reload&&oldOrder){
        const next=exact.hammerPair.order;
        const added=next.find(name=>!oldOrder.includes(name));
        const order=oldOrder.map(name=>next.includes(name)?name:added);
        i.hammerPair={...exact.hammerPair,order};
        if(swap?.index>=0){
          const label=swap.index===0?'第一把':'第二把';
          const answer=exact.answer.replace('\n','\n'+label+'从'+swap.from+'换成'+swap.to+'。\n');
          exact={...exact,answer,evidence:{...exact.evidence,chars:answer.length}};
        }
      }
    }
    if(exact?.evidence?.retrieval==='aspect-reload'){i.reload=exact.tag;i.reloadMode=exact.reloadMode;i.reloadHammer=exact.reloadHammer;}
    if(exact?.videoContext){
      i.videoContext=exact.videoContext;
      if(continuation)i.videoOrigin=videoRef.origin;
      if(continuation&&exact.videoContext.bv!==videoRef.target.bv){
        const note=runQuestion(pickupQuery)?'这条记录来自另一条视频。':'这条建议来自另一条视频。';
        const answer=exact.answer.replace('\n','\n'+note+'\n');
        exact={...exact,answer,evidence:{...exact.evidence,chars:answer.length}};
      }
    }
    if(exact?.gap)i.related=true;
    if(clarifyPickup){
      i.videoContext=prior.intent.videoContext;
      i.videoOrigin=videoRef.origin;
      i.pickupPrompt={original:both?pendingPickup.original:videoRef.original,pair:prior.intent.videoPair,timing:both?pendingPickup.timing:timing};
    }
    if(continuation&&exact?.gap){
      i.videoContext=prior.intent.videoContext;
      i.videoOrigin=videoRef.origin;
      if(runQuestion(pickupQuery)){
        i.videoGap={original:videoRef.original};
        exact={...exact,gap:exact.gap+'\n核对范围：'+videoRef.ref};
      }
    }
    if(i.videoContext){
      i.videoPart=pickupContext(pickupQuery);
      i.videoPair=pickupPair(pickupQuery);
    }
    if(side?.gap)i.coachPair=prior.intent.coachPair;
    if(exact&&!exact.gap){
      i.related=true;
      if(exact.intent==='coach'){
        i.coachTopic=exact.topic;
        i.coachPair=comparisonContext(exact,prior?.intent);
      }
      i.entity=exact.tag?.split(/[ /]/)[0];i.kind=exact.intent;
      i.duration=/秒|窗口|多久|时间/.test(effective);
      if(!i.game&&exact.evidence?.game)i.game=exact.evidence.game;
      i.intent=exact.intent==='unlock'?'unlock':'mechanic';
      i.normalized=[i.game?'哈'+i.game:'',exact.tag,exact.intent].filter(Boolean).join(' ');
    }
    if(!exact&&proof?.identify){
      const entities=proof.identify(effective);
      if(entities.length&&/怎么|为什么|什么|多少|条件|解锁|作用|效果|几秒|几级|可不可以|能否|能不能|能出|能拿|互斥|多久|前置|伤害|搭配|推荐|介绍/.test(effective)){
        i.related=true;
        i.normalized=[i.normalized,...entities.filter(t=>!i.normalized.includes(t))].filter(Boolean).join(' ').slice(0,96);
        if(['other','social'].includes(i.intent))i.intent='mechanic';
      }
    }
    if(sourceReply){
      if(!allowed())return null;
      const answer=side?.source||videoRef.source||describeSource(prior,proof);
      let receipt;
      try{receipt=await send(answer)}catch{}
      const ok=receipt?.ok===true;
      const verdict=evaluate({question:q,answer,source:'kb',evidence:{grounded:true}});
      const entry={id:randomUUID(),at:clock(),key:'0.other.general.topic',source:side?.source?'kb':prior.source,
        topic:'资料来源',status:ok?'sent':'failed',score:verdict.score,baseScore:verdict.score,
        dimensions:verdict.dimensions,issues:verdict.issues,candidates:[],version:0,improved:false,error:''};
      store.record(entry);
      if(ok)feedback.remember({id:entry.id,event,replyIds:receipt.replyIds,answer,now:clock(),auxiliary:true});
      return entry;
    }
    if(!i.related&&!initial&&signal?.kind==='negative'){
      // A correction can flag the prior answer but cannot rewrite game facts.
      return null;
    }
    // An unqualified request for a screenshot or a non-game group file is not
    // permission to show unrelated high-heat runs or an empty game lookup.
    if(!i.related&&i.intent==='social'&&!exact)return null;
    if(!i.related&&initial&&/截图|战绩|群文件|资料/.test(q)&&
      (!/游戏|哈迪斯|hades|通关|热度|恐惧|名人堂|新图|自动收录|祝福|胜率|样本/i.test(q)&&
       /^(群内通关截图|图库中|群文件里暂时)/.test(initial)))return null;
    const tooBroad=i.game===2&&!i.weapon&&/怎么选祝福|抓什么祝福|拿什么祝福|先练哪个武器|祝福怎么选/.test(q)&&
      !/法杖|战衣|黑甲|双刀|火炬|月石斧|头骨|武器形态|宙斯|赫拉|阿波罗|火神|海神/.test(q);
    const previous=prior&&(effective!==q||revisit)?prior.answer:'';
    const conflicting=!!(i.game===2&&i.weapon&&/^[剑盾拳弓矛炮]/.test(i.weapon)||i.game===1&&i.weapon&&/^[杖斧刀炬骷黑]/.test(i.weapon)||
      i.game===2&&i.level!==null&&/热/.test(i.normalized)&&!/恐惧/.test(i.normalized)||i.game===1&&i.level!==null&&/恐惧/.test(i.normalized));

    const id=randomUUID(),key=policyKey(i),pref=store.preference(key,now);
    const stages=[];
    const candidates=[];
    function add(answer,source,evidence,reason){
      const text=String(answer||'').trim();
      if(archivedGate&&(source!=='guides'||!text.includes('旧版本')||
         text.split('\n')[1]?.trim()!==archivedGate+' 祝福前置'))return;
      if(!text||(!archived(effective)&&/旧版本，仅供参考/.test(text))||candidates.some(c=>c.answer===text))return;
      const result=evaluateCandidate(effective,text,source,evidence||evidenceFor(source,text),previous,reason);
      candidates.push(result);
    }
    if(conflicting||tooBroad||i.exclude||specific)initial=null;
    if(!conflicting&&exact?.answer)add(exact.answer,'kb',exact.evidence);
    else if(initial&&effective===q&&!exact)add(initial,sourceOf(initial));
    const base=candidates[0];
    const statsRequest=(i.weapon||/(?:名人堂|战绩|截图|通关|样本|这批图|这些图)/.test(effective))&&/常见|常用|最多|分布|组合|共现|胜率|成功率|通关率|保证通关|必拿|还原|完整配装|出现率|频率|统计/.test(effective);
    const runOnly=statsRequest||i.intent==='run'||(i.level!==null&&/镜子|契约|誓约|圣镜/.test(effective))||/名人堂|通关截图|新图|自动收录|结算图/.test(q);
    const relation=/友情值|好感度|增加好感|提升好感|怎么触发|怎么获得|机制|能不能叠加/.test(q);
    const compatibility=/能出|不能出|能拿|不能拿|互斥|兼容|能选|可以出|同时选/.test(q);
    const requiresFacts=!archivedGate&&!runOnly&&(i.intent==='mechanic'||compatibility||/几滴|升满|升级需要|满级消耗/.test(q))&&!/资料|攻略/.test(q);
    const exactLevel=i.level!==null;
    let error='',knowledgeRelated=!!exact;
    if(i.related&&!exact&&!conflicting&&!tooBroad&&!specific){
      for(const route of ROUTES){
        const query=archivedGate&&route==='guides'?effective:statsRequest&&route==='runs'?(effective+' 通关样本'):i.queries[route];
        if(!query||(runOnly&&route!=='runs')||(requiresFacts&&route!=='guides'))continue;
        if(route==='runs'&&base?.source==='runs'&&(/名人堂|镜子|契约|誓约|自动收录|新图|seeded|以下|以上|到\d|至\d/i.test(q)||base.safe)&&!base.issues.some(mismatch))continue;
        try{
          let val=lookup(route,query,i,effective);
          if(!val)continue;
          if(route==='guides'&&/旧版本/.test(val)&&!archived(effective))continue;
          if(route==='guides'&&exactLevel&&!runOnly&&!val.includes(i.level+(i.game===2?'恐惧':'热')))val='没有相同难度的实测依据，以下是通用配装参考。\n'+val;
          add(val,route);
        }catch{error='retriever_error'}
      }
    }
    function choose(){
      let valid=candidates.filter(c=>c.safe);
      if(revisit&&!exact){
        const others=valid.filter(c=>c.answer!==prior.answer&&c.source!==prior.source);
        if(others.length)valid=others;
        else valid=valid.filter(c=>!c.issues.includes('repeated_answer'));
      }
      if(runOnly)valid=valid.filter(c=>c.source==='runs');
      if(requiresFacts)valid=valid.filter(c=>c.source==='kb');
      if(!valid.length)return null;
      if(exactLevel&&valid.some(c=>c.source==='runs'))return valid.find(c=>c.source==='runs');
      if(/群文件|资料|面板|锤子|旧版/.test(q)&&valid.some(c=>c.source==='guides'))return valid.find(c=>c.source==='guides');
      if(/群友|大家|群里/.test(q)&&valid.some(c=>['live','experience'].includes(c.source)))return valid.find(c=>['live','experience'].includes(c.source));
      if(pref){
        const match=valid.find(c=>c.source===pref.route);
        if(match&&match.score>=Math.max(...valid.map(c=>c.score)))return match;
      }
      return valid[0];
    }
    // Before sending a non-exact hit, let the utility model veto bad
    // matches. A time-limited advisory vote cannot bypass any hard gate.
    let budget=1800;
    async function screen(){
      for(let c=choose();c;c=choose()){
        if(!judge||!budget||exact||c.reviewed||!allowed()||!['kb','guides','experience','runs','live'].includes(c.source))return c;
        const start=Date.now();
        let timer,label;
        try{
          label=await Promise.race([Promise.resolve().then(()=>judge({question:effective,answer:c.answer})),
            new Promise(resolve=>{timer=setTimeout(()=>resolve('skipped'),budget)})]);
        }catch{label='skipped'}
        finally{clearTimeout(timer);budget=Math.max(0,budget-(Date.now()-start))}
        c.reviewed=label||'skipped';
        if(!['off_topic','abstain','generic'].includes(label))return c;
        c.safe=false;
        c.score=Math.min(c.score,40);
        c.issues=[...new Set([...c.issues,'review_'+label])];
      }
      return null;
    }
    let selected=await screen();
    if(!selected&&archivedGate&&!exact){
      exact={intent:'guide',gap:'二代旧版群文件里没有找到「'+archivedGate+'」的同名前置记录。可以提供旧图鉴截图或当时的祝福名称，方便核对版本。'};
    }
    if(!selected&&!runOnly&&!base?.fatal&&!exact&&!conflicting&&!tooBroad){
      const started=clock();
      const alternative=retryQuery(effective);
      for(const query of new Set([effective,alternative])){
        if(!query||!allowed())break;
        if(query!==effective&&(compatibility||relation||!i.related||clock()-started>20000||!i.weapon&&!i.normalized.includes(' ')))break;
        try{
          const hit=await service.execute(query,{timeout:query===effective?125000:18000});
          stages.push(hit?.evidence?.stage||'other');
          if(hit.related){
            knowledgeRelated=true;
            if(hit.answer)add(hit.answer,'kb',hit.evidence);
            else if(!candidates.length)candidates.push(evaluateCandidate(effective,'','kb',hit.evidence,previous,'no_evidence'));
          }
        }catch(e){error=e?.name==='TimeoutError'?'kb_timeout':e?.name==='KnowledgeBusy'?'kb_busy':e?.name==='KnowledgeUnavailable'?'kb_offline':'kb_service';break}
        selected=await screen();
        if(selected||query===alternative||!i.related||candidates.at(-1)?.fatal)break;
      }
    }
    if(!selected&&play&&!conflicting&&!candidates.some(c=>c.fatal||c.issues.includes("weak_evidence"))&&!exact&&!runOnly){
      exact=playAnswer(play);
      add(exact.answer,'kb',exact.evidence);
      selected=choose();
    }
    if(!i.related&&!knowledgeRelated&&!base)return null;
    const first=base||candidates[0]||evaluateCandidate(effective,'','none',{},previous,'no_evidence');
    const blocked=candidates.some(c=>c.fatal)&&!selected;
    const issues=[...new Set(candidates.flatMap(c=>c.issues))];
    const fallback=selected?null:tooBroad?'殿下，二代要先看武器和形态。你用的是法杖、双刀、火炬、斧、头骨还是战衣？告诉我形态后我再按普攻、特技或法阵查配装。':conflicting?'殿下，游戏代数和武器或难度用词对不上。一代用热度，二代用恐惧，能确认一下你想查哪一代、哪把武器吗？':exact?.gap?exact.gap:exact?.insufficient?'殿下，资料有这个条目，但没列出你问的细节，我就不猜了。':(candidates.find(c=>c.issues.includes('no_result')&&!c.fatal&&['runs','experience','guides'].includes(c.source))?.answer||clarification(i,error,issues));
    let answer=selected?.answer||fallback;
    if(selected){
      const composed=present({question:effective,intent:i,selected,sourceOnly:runOnly,
        alternative:candidates.find(c=>c.safe&&c.source==='guides')});
      if(composed!==answer&&composed.length<=680){
        const checked=evaluateCandidate(effective,composed,selected.source,{grounded:true},previous);
        if(checked.safe&&checked.score>=selected.score)answer=composed;
      }
    }
    if(play&&selected?.answer===exact?.answer&&exact?.evidence?.sources)i.playRefs=play.row.refs;
    const sentEval=evaluateCandidate(effective,answer,selected?.source||'fallback',selected?{grounded:true}:{grounded:false},previous,selected?'':'gap');
    const entry={id,at:clock(),key,stages,topic:i.normalized||'未分类游戏问题',version:pref?.version||0,source:selected?.source||'fallback',
      score:selected?Math.min(sentEval.score,selected.score):Math.min(35,sentEval.score),baseScore:first.score,
      issues:selected?[...new Set([...selected.issues,...sentEval.issues])]:[...new Set([...issues,...sentEval.issues])],
      dimensions:sentEval.dimensions,error,improved:!!selected&&(!first.safe||selected.score>=first.score+10),
      candidates:candidates.map(({source,safe,score,issues})=>({source,safe,score,issues})),status:'pending'};
    let ticket=null;
    if(blocked||sentEval.fatal)entry.status='blocked';
    else if(!allowed())entry.status='cancelled';
    else {
      // A request for clarification is not a failed lookup. Never promise
      // proactive contact on ambiguous, unsafe or non-game messages.
      if(pending&&!selected&&i.related&&!conflicting&&!tooBroad&&!clarifyPickup&&!side?.gap&&
         !i.gateSource?.old&&!archived(effective)&&!sourceReply&&i.intent!=='social'&&
         !/^(?:这|那|哪个|什么意思|怎么办|啥|详细点|为什么|怎么弄|还有呢|没听懂)[呢吗啊?。!]*$/.test(effective)&&
         !/请说一下|请先指定|请告诉我|你想确认的是|你指的(?:是|哪)|想问哪|哪一个|需要你补充/.test(exact?.gap||'')){
        ticket=pending.prepare(event,effective);
        if(ticket)answer=promised;
      }
      let receipt;
      try{if(allowed())receipt=await send(answer)}catch{receipt=null}
      if(ticket)pending.settle(ticket,receipt?.ok===true);
      if(pending&&selected&&receipt?.ok===true)pending.resolved(event,effective);
      entry.status=receipt?.ok===true?'sent':'failed';
      if(entry.status==='sent'){
        if(selected?.source==='kb')i.followTopic=followTopic(effective,answer);
        feedback.remember({id,event,answer,replyIds:receipt.replyIds,now:clock(),coachContinuation:
          !!correction||!!resolved||!!expand||!!version||!!(i.rerollMenu&&(prior?.intent?.rerollMenu||prior?.intent?.hammerSlots))||
          !!(i.hammerSlots&&(prior?.intent?.hammerSlots||prior?.intent?.eligibility||prior?.intent?.hammerSource))||
          !!(i.eligibility&&prior?.intent?.eligibility)||!!swap||!!(i.hammerSource&&(prior?.intent?.reload||prior?.intent?.hammerSource))||!!reload||!!(i.reload&&prior?.intent?.reload)||!!clarifyPickup||!!continuation||!!((i.coachTopic||i.coachPair)&&(prior?.intent?.coachTopic||prior?.intent?.coachPair))});
        if(recent.size>=256)recent.delete(recent.keys().next().value);
        recent.set(id,{intent:i,answer,source:entry.source,verified:!!exact?.answer,kind:exact?.intent,query:effective,at:clock()});
      }
    }
    store.record(entry);
    if(entry.status==='sent'&&!ticket&&i.related&&!blocked&&!error){
      if(selected?.reviewed&&answer===selected.answer)store.assess?.(id,selected.reviewed);
      else reviewDelivered(id,effective,answer);
    }
    return entry;
  }
  return {observe,reply,store,valid,close,pending,noteDelivery,serviceStatus:service.status,drain:()=>Promise.all([...pendingReviews])};
}
