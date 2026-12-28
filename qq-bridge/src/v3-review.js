import {controllerAdvice} from './v3-input.js';
import {archived,currentAnswer} from './v31-editions.js';
import {modernDuo} from './v31-duos.js';
import {videoAnswer} from './v32-video.js';
import {present} from './v3-present.js';
import {aspectQuestion} from './v3-aspect-compare.js';
import {glossaryAnswer} from './v3-glossary.js';
import {protectKnowledge} from './v3-service.js';
import { constrainAnswer,scopeQuestion } from './v3-evidence.js';
import { randomUUID } from 'node:crypto';
import { parseIntent } from './v3-intent.js';
import { evaluate,containsContact } from './v3-quality.js';
import { createFeedback } from './v3-feedback.js';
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
const retryRequest=/(?:重新|再|换个(?:角度|思路|说法)|换一种)(?:帮我)?(?:查|说|答|讲|解释|核对|回答)|^(?:你)?换个(?:思路|答案|说法)|能不能更具体|说具体点|详细一点/;
const asksForSource=/数据来源|资料来源|出处呢|依据呢|从哪查|根据什么|来源是什么|有证据吗/;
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
    const qualifier=/前置|怎么出/.test(q)?'前置是什么':/秒|多久/.test(q)?'反弹持续多久':/伤害/.test(q)?'各品质伤害':/滴血/.test(q)?'升满要几滴血':'有什么效果';
    return (prev.game?'哈'+prev.game:'')+prev.entity+qualifier;
  }
  if(!prev.weapon||/一代|二代|哈[12一二]/.test(q))return q;
  if(!/锤|镜子|祝福|特攻|普攻|投弹|契约|誓约|打法|配置|配装|伤害|解锁|热|恐惧|手法|怎么选/.test(q))return q;
  const lv=next.level===null&&prev.level!==null&&!/锤|解锁|面板/.test(q)?prev.level+(prev.game===2?'恐惧':'热'):'';
  return [prev.weapon,lv,q,/锤|镜子|配装|手法/.test(q)?'攻略':''].filter(Boolean).join(' ');
}
function describeSource(prior){
  if(prior.kind==='video')return '来自 B 站 Mysterra 的教学演示和作者简介，属于玩家经验。'+prior.answer.split('\n').at(-1);
  if(prior.kind==='verified'){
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
  const response=await request('http://127.0.0.1:8090/v1/hades/ask',{
    method:'POST',headers:{'Content-Type':'application/json'},redirect:'error',
    body:JSON.stringify({question:scopeQuestion(question).query}),signal:AbortSignal.timeout(timeout)
  });
  if(!response.ok)throw Error('kb_http');
  const data=await response.json();
  if(typeof data.related!=='boolean'||typeof data.searched!=='boolean')throw Error('kb_shape');
  const chars=Math.max(0,Number(data.evidence_chars)||0);
  const retrieval=String(data.retrieval||'none');
  const grounded=chars>0&&!['unconfirmed','silent','none'].includes(retrieval);
  const answer=data.searched&&data.related&&(grounded||retrieval==='local-advice')?clean(data.answer):'';
  return {related:data.related,answer:constrainAnswer(answer,scopeQuestion(question).game),evidence:{grounded,chars,retrieval}};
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
export function createReviewer({root,group,lookup,ask=askKnowledge,clock=Date.now,ledger,logger=()=>{},schedule=true,canPromote,proof=null,judge=null}){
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
  function close(){clearInterval(sweep);recent.clear();handled.clear();store.close?.()}
  function observe(event){
    if(!valid(event))return null;
    const signal=feedback.observe(event,clock());
    if(signal)store.feedback(signal);
    return signal;
  }
  async function reply({event,question,initial,signal,send,allowed=()=>true}){
    if(!valid(event)||!event.message.some(p=>p.type==='at'&&String(p.data?.qq)===String(event.self_id))||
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
    const sourceReply=prior&&asksForSource.test(q);
    const revisit=prior&&retryRequest.test(q)&&q.length<=42&&!parseIntent(q).weapon;
    const effective=sourceReply||revisit?prior.query:followup(q,prior?.intent);
    const i=parseIntent(effective);
    const exact=sourceReply||archived(effective)?null:(modernDuo(effective,proof)||proof?.exact(effective)||videoAnswer(effective)||currentAnswer(effective)||glossaryAnswer(effective)||controllerAdvice(effective)||aspectQuestion(effective));
    if(exact){
      i.related=true;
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
      const answer=describeSource(prior);
      let ok=false;
      try{ok=(await send(answer))?.ok===true}catch{}
      const verdict=evaluate({question:q,answer,source:'kb',evidence:{grounded:true}});
      const entry={id:randomUUID(),at:clock(),key:'0.other.general.topic',source:prior.source,
        topic:'资料来源',status:ok?'sent':'failed',score:verdict.score,baseScore:verdict.score,
        dimensions:verdict.dimensions,issues:verdict.issues,candidates:[],version:0,improved:false,error:''};
      store.record(entry);return entry;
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
    const candidates=[];
    function add(answer,source,evidence,reason){
      const text=String(answer||'').trim();
      if(!text||(!archived(effective)&&/旧版本，仅供参考/.test(text))||candidates.some(c=>c.answer===text))return;
      const result=evaluateCandidate(effective,text,source,evidence||evidenceFor(source,text),previous,reason);
      candidates.push(result);
    }
    if(conflicting||tooBroad)initial=null;
    if(!conflicting&&exact?.answer)add(exact.answer,'kb',exact.evidence);
    else if(initial&&effective===q&&!exact)add(initial,sourceOf(initial));
    const base=candidates[0];
    const statsRequest=(i.weapon||/(?:名人堂|战绩|截图|通关|样本|这批图|这些图)/.test(effective))&&/常见|常用|最多|分布|组合|共现|胜率|成功率|通关率|保证通关|必拿|还原|完整配装|出现率|频率|统计/.test(effective);
    const runOnly=statsRequest||i.intent==='run'||(i.level!==null&&/镜子|契约|誓约|圣镜/.test(effective))||/名人堂|通关截图|新图|自动收录|结算图/.test(q);
    const relation=/友情值|好感度|增加好感|提升好感|怎么触发|怎么获得|机制|能不能叠加/.test(q);
    const compatibility=/能出|不能出|能拿|不能拿|互斥|兼容|能选|可以出|同时选/.test(q);
    const requiresFacts=!runOnly&&(i.intent==='mechanic'||compatibility||/几滴|升满|升级需要|满级消耗/.test(q))&&!/资料|攻略/.test(q);
    const exactLevel=i.level!==null;
    let error='',knowledgeRelated=!!exact;
    if(i.related&&!exact&&!conflicting&&!tooBroad){
      for(const route of ROUTES){
        const query=statsRequest&&route==='runs'?(effective+' 通关样本'):i.queries[route];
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
    let selected=choose();
    if(!selected&&!runOnly&&!base?.fatal&&!exact&&!conflicting&&!tooBroad){
      const started=clock();
      for(const query of new Set([effective,i.queries.kb])){
        if(!query||!allowed())break;
        if(query!==effective&&(compatibility||relation||!i.related||clock()-started>20000||!i.weapon&&!i.normalized.includes(' ')))break;
        try{
          const hit=await service.execute(query,{timeout:query===effective?125000:18000});
          if(hit.related){
            knowledgeRelated=true;
            if(hit.answer)add(hit.answer,'kb',hit.evidence);
            else if(!candidates.length)candidates.push(evaluateCandidate(effective,'','kb',hit.evidence,previous,'no_evidence'));
          }
        }catch(e){error=e?.name==='TimeoutError'?'kb_timeout':e?.name==='KnowledgeBusy'?'kb_busy':e?.name==='KnowledgeUnavailable'?'kb_offline':'kb_service';break}
        selected=choose();
        if(selected||query===i.queries.kb||!i.related||candidates.at(-1)?.fatal)break;
      }
    }
    if(!i.related&&!knowledgeRelated&&!base)return null;
    const first=base||candidates[0]||evaluateCandidate(effective,'','none',{},previous,'no_evidence');
    const blocked=candidates.some(c=>c.fatal)&&!selected;
    const issues=[...new Set(candidates.flatMap(c=>c.issues))];
    const fallback=selected?null:tooBroad?'殿下，二代要先看武器和形态。你用的是法杖、双刀、火炬、斧、头骨还是战衣？告诉我形态后我再按普攻、特技或法阵查配装。':conflicting?'殿下，游戏代数和武器或难度用词对不上。一代用热度，二代用恐惧，能确认一下你想查哪一代、哪把武器吗？':exact?.insufficient?'殿下，资料有这个条目，但没列出你问的细节，我就不猜了。':(candidates.find(c=>c.issues.includes('no_result')&&!c.fatal&&['runs','experience','guides'].includes(c.source))?.answer||clarification(i,error,issues));
    let answer=selected?.answer||fallback;
    if(selected){
      const composed=present({question:effective,intent:i,selected,sourceOnly:runOnly,
        alternative:candidates.find(c=>c.safe&&c.source==='guides')});
      if(composed!==answer&&composed.length<=680){
        const checked=evaluateCandidate(effective,composed,selected.source,{grounded:true},previous);
        if(checked.safe&&checked.score>=selected.score)answer=composed;
      }
    }
    const sentEval=evaluateCandidate(effective,answer,selected?.source||'fallback',selected?{grounded:true}:{grounded:false},previous,selected?'':'gap');
    const entry={id,at:clock(),key,topic:i.normalized||'未分类游戏问题',version:pref?.version||0,source:selected?.source||'fallback',
      score:selected?Math.min(sentEval.score,selected.score):Math.min(35,sentEval.score),baseScore:first.score,
      issues:selected?[...new Set([...selected.issues,...sentEval.issues])]:[...new Set([...issues,...sentEval.issues])],
      dimensions:sentEval.dimensions,error,improved:!!selected&&(!first.safe||selected.score>=first.score+10),
      candidates:candidates.map(({source,safe,score,issues})=>({source,safe,score,issues})),status:'pending'};
    if(blocked||sentEval.fatal)entry.status='blocked';
    else if(!allowed())entry.status='cancelled';
    else {
      let receipt;
      try{receipt=await send(answer)}catch{receipt=null}
      entry.status=receipt?.ok===true?'sent':'failed';
      if(entry.status==='sent'){
        feedback.remember({id,event,answer,replyIds:receipt.replyIds,now:clock()});
        if(recent.size>=256)recent.delete(recent.keys().next().value);
        recent.set(id,{intent:i,answer,source:entry.source,verified:!!exact?.answer,kind:exact?.intent,query:effective,at:clock()});
      }
    }
    store.record(entry);
    if(entry.status==='sent'&&i.related&&!blocked&&!error){
      reviewDelivered(id,effective,answer);
    }
    return entry;
  }
  return {observe,reply,store,valid,close,serviceStatus:service.status,drain:()=>Promise.all([...pendingReviews])};
}
