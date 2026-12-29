import {scopeQuestion} from './v3-evidence.js';
import {targetedAnswer} from './v313-answers.js';
import {playRequest} from './v311-play.js';
import {aspects2} from './v3-aspects2.js';

const compact=s=>s.normalize('NFKC').replace(/\s+/gu,'').replace(/[?!。]+$/u,'');

// The caller owns author, quote, delivery, source and expiry checks. Keep
// only a closed topic label, never interpolate a previous answer into a query.
export function followTopic(question,answer){
 if(typeof question!=='string'||typeof answer!=='string'||!question||!answer||
    question.length>300||answer.length>1200)return null;
 const scope=scopeQuestion(question);
 if(scope.cross)return null;
 const q=compact(scope.query),a=compact(answer);
 if(/对比|比较|区别|换成|不是|群友|截图|名人堂|历史版本|旧版|补丁|视频|来源|出处/.test(q))return null;
 if(scope.game!==2&&a.startsWith('【一代】战冲「利刃冲刺」')){
  const rest=q.replace(/利刃冲刺|阿瑞斯的?冲刺|战神的?冲刺|战冲刺?/,'');
  if(/冲|反弹|雅典娜|[剑弓拳矛盾炮杖刀炬斧骷黑][一二三四1-4]/.test(rest))return null;
  const exact=targetedAnswer(question);
  if(exact?.tag==='利刃冲刺'&&exact.answer&&compact(exact.answer)===a)return 'ares-dash';
 }
 if(scope.game===1||!a.startsWith('【二代】'))return null;
 const body=q.replace(/^二代/,'');
 if(a.includes('杖3')&&a.includes('摩墨斯形态')){
  if(playRequest(question)?.id==='杖3'&&a.includes(compact(aspects2.杖3.mechanic)))return 'momus';
  if(body==='杖3没蓝怎么办'&&a.includes('已经放出的Ω招式')&&a.includes('明光汇流'))return 'momus';
 }
 if(/提丰|堤丰/.test(body)&&/剧情|真正|彻底|永久|永远|铲除|不再复活|魔物解离/.test(body)&&
    a.startsWith('【二代】要在剧情上彻底击败提丰')&&a.includes('魔物解离')&&a.includes('时间消逝'))return 'typhon';
 if(body.includes('魔物解离')&&a.startsWith('【二代】「魔物解离」首次解锁')&&a.includes('吉加罗斯'))return 'typhon';
 if(body.includes('吉加罗斯')&&a.startsWith('【二代】缺吉加罗斯就走地底')&&a.includes('扎格列欧斯'))return 'typhon';
 return null;
}

export function expandFollowup(question,topic){
 if(!topic||typeof question!=='string'||question.length>40)return null;
 const q=compact(question).replace(/^(?:那么|那)[,，]?/,'').replace(/(?:的)?(?:呢|啊|呀)$/,'');
 // Full-string matches only: an explicit change of deity, weapon, version,
 // or a compound request must remain available to the ordinary router.
 if(topic==='ares-dash'){
  const m=q.match(/^(?:(10|[1-9一二三四五六七八九十])级(普通|稀有|史诗|英雄)?|(普通|稀有|史诗|英雄)(10|[1-9一二三四五六七八九十])级)(?:的)?(?:面板|数值|伤害|每击伤害)?(?:是多少|多少|几点|多少点)?$/);
  if(m){
   const n=m[1]||m[4],level=Number(n)||'一二三四五六七八九十'.indexOf(n)+1;
   return '一代利刃冲刺'+level+'级'+(m[2]||m[3]||'')+'面板';
  }
  if(/^(?:旋风)?(?:持续(?:时间|多久|多长时间|几秒|多少秒)|能持续多久|几秒)$/.test(q))return '一代利刃冲刺持续多久';
  if(/^(?:攻击间隔|间隔|触发间隔|多久攻击一次|多久触发一次)$/.test(q))return '一代利刃冲刺攻击间隔';
 }
 if(topic==='momus'&&/^(?:如果|要是)?(?:没(?:有)?(?:蓝|魔力)|缺蓝|缺魔力|断蓝|魔力(?:不足|不够|用完|耗尽)|蓝量?(?:不足|不够|用完|空)|回蓝慢)(?:了)?(?:怎么办|咋办|怎么打)?$|^回蓝怎么选$/.test(q))
  return '二代杖3没蓝怎么办';
 if(topic==='typhon'){
  if(/^(?:咒语|配方|材料|解锁条件|怎么出配方|配方怎么出|怎么解锁配方|配方怎么解锁|没出配方|缺什么材料)$/.test(q))
   return '二代魔物解离的配方怎么解锁';
  if(/^(?:缺|没|没有)?吉加罗斯(?:怎么拿|怎么获得|怎么找|怎么获取|在哪|在哪里|怎么办)?$/.test(q))
   return '二代吉加罗斯怎么拿';
 }
 return null;
}
