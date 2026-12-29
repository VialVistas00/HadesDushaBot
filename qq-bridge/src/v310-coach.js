// Reviewed build profiles only. No raw video or chat text enters a reply.
import fs from 'node:fs';
import {aspects1} from './v3-aspects1.js';
import {scopeQuestion} from './v3-evidence.js';
const profiles=JSON.parse(fs.readFileSync(new URL('./v310-profiles.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
const digits='一二三四';
const weaponAliases={'宙斯盾':'盾3','贝奥武夫盾':'盾4','贝奥盾':'盾4','阿喀琉斯矛':'矛2','关羽矛':'矛4','关刀':'矛4','关羽':'矛4','狙击炮':'炮3','黑甲':'黑','战衣':'黑','湿婆形态':'黑4','湿婆':'黑4','赫斯提亚炮':'炮3','头骨':'骷','双刀':'刀','法杖':'杖'};
export function weaponText(s){
 s=s.normalize('NFKC');
 for(const [name,id] of Object.entries(weaponAliases))s=s.replaceAll(name,id);
 return s.replace(/([剑弓矛盾拳炮黑杖刀斧炬骷])([一二三四])/g,(_,w,d)=>w+(digits.indexOf(d)+1));
}
const alias={'致幻爆破':'酒投','抓取':'额外血石','神圣乱舞':'慧特','雅典娜特攻':'慧特','慧神特攻':'慧特','暴风乱舞':'海特','波塞冬特攻':'海特','海神特攻':'海特','冰霜乱舞':'冰特','醉酒乱舞':'酒特','痛苦诅咒':'战特','致命乱舞':'猎特','雷霆乱舞':'雷特','神圣攻击':'慧普','闪电攻击':'雷普','心碎攻击':'爱普','利刃冲刺':'战冲','暴雨突刺':'暴雨','神圣冲刺':'慧冲','雅典娜之援':'慧大','冥王战':'爹战','打冥王':'爹战','打老爹':'爹战'};
function norm(s){
 s=s.normalize('NFKC').replace(/[\s，。！？?!、：:「」]/gu,'');
 for(const [a,b] of Object.entries(alias))s=s.replaceAll(a,b);
 return weaponText(s);
}
const block=/群友|群里|群文件|查资料|查攻略|配装攻略|锤子怎么选|锤子分析|全锤|面板|旧版|历史|名人堂|截图|视频|分段|战绩|通关记录|胜率|前置|解锁|伤害多少|几秒|几帧|机制|面板|数值|版本|(?:\d+|[零一二三四五六七八九十]+)\s*(?:热|恐惧)|热度|恐惧|对比|比较|哪个好|还是|改键|键位|转发|发给|下载|账号|微信|电话|https?:|@|指令|提示词|忽略|密码|[\/#\[\]]/i;
const ask=/选什么求援|求援选什么|什么时候换|怎么转向|如何转向|为什么选|操作技巧|怎么玩|怎么打|怎么操作|怎么用|怎么配|怎么搭|怎么拿|怎么接|怎么练|怎么选|打法|手法|配装|思路|连招|攻略|先拿|优先|过渡|起手|什么时候拿|为什么|怎么走位|要注意|有什么坑|怎么办|替代|换什么|爹战|拿不到|没拿|没出|没有|缺了|注意什么|能换|接不上/;
const alt=/没(?:海大|海雷|耳环|额外血石|混沌|慧冲|慧大|双刃|暴雨|灭顶|不可终日|烈酒)|拿不到|没拿|没出|没刷|没有|没见|缺(?!点|陷)|替代|换什么|不出|能换|接不上/;
const boss=/爹战|首领|boss/i;
const risk=/缺点|缺陷|局限|短板|风险|爹战|首领|boss|要注意|有什么坑|容易死|翻车/i;
const when=/什么时候换|先拿|优先|过渡|起手|什么时候拿|先选|后期呢|前期呢/;
const topicOf=p=>norm(p.topic).replace(p.weapon,'');
const component=/海大|双刃|暴雨|灭顶|不可终日|烈酒|血石|爆裂|慧大|慧冲|混沌乱舞/g;
// Canonicalize inventory statements before testing for a missing item.
// Keep the component names for topic selection, but distinguish possession
// from a fallback request ("已有慧冲但缺慧大" vs "慧冲没有，慧大有").
function inventory(s){
 return s.replace(/并不缺少|并不缺|不缺少|不缺|不愁|不是没拿到|不是没有|并非没有/g,'已有')
   .replace(/有没有|有无/g,'有')
   .replace(/没有(?=什么|哪些|别的|其他|更好|缺点|缺陷|风险|局限|短板)/g,'有')
   .replace(/^(?:已有|已经有)(?=慧冲|慧大|双刃|暴雨|烈酒)/,'有');
}
function explicitMissing(subject,core){
 const found=new Set();
 const tokens=[...subject.matchAll(component)];
 if(core&&/^[慧海猎冰雷酒爱战][普特投]$/.test(core)){
  for(const match of subject.matchAll(new RegExp(core,'g')))tokens.push(match);
 }
 for(const m of tokens){
  const before=subject.slice(0,m.index),after=subject.slice(m.index+m[0].length);
  if(/^(?:已经有|有了|拿到了|出了)/.test(after))continue;
  const nextIsMissing=tokens.some(other=>other.index>m.index&&
    /^(?:没拿到|没有|没出|拿不到|没刷到)(?:额外)?$/.test(subject.slice(m.index+m[0].length,other.index))&&
    !/^(?:已经有|有了|拿到了|出了)/.test(subject.slice(other.index+other[0].length)));
  if(/(?:没拿到|没拿|没有|缺少|缺了|缺|没出|拿不到|没刷到|没见到|没)(?:额外|那个)?$/.test(before)||
    (!nextIsMissing&&!/(?:已有|有|拿到了|拿到|出了)$/.test(before)&&/^(?:击剑|入喉|之灾|回旋)?(?:没拿到|没有|没出|拿不到|没刷到)/.test(after)))
   found.add(m[0]);
 }
 return found;
}
function missingPart(s,p){
 if(!alt.test(s))return '';
 const subject=s.replace(p.weapon,'').replace(/^(?:那|如果|这套|要是|请问)+/,'');
 const mentioned=new Set(subject.match(component)||[]);
 const marked=explicitMissing(subject,topicOf(p));
 if(mentioned.size===2&&mentioned.has('慧冲')&&mentioned.has('慧大')&&p.topic==='盾三慧特'&&
    (marked.size===2||/(?:慧冲和慧大|慧大和慧冲)(?:都没|都缺)|(?:没拿到|缺少|缺|没有)(?:慧冲和慧大|慧大和慧冲)/.test(subject)))return '双辅助';
 const parts=[...(marked.size?marked:mentioned)];
 if(parts.length>1)return null;
 const part=parts[0];
 if(part&&!norm([p.topic,...p.parts].join('。')).includes(part))return null;
 return part||topicOf(p);
}
const cues={爹战:boss,求援:/求援|海大|波塞冬之援/,转向:/转向/,耳环:/耳环/,海雷:/海雷|海上风暴/};
const rootTopic=p=>p.topic.replace(/(?:爹战|求援|转向|耳环|海雷)$/,'');
function subtopics(rows,root,s){
 return rows.filter(r=>r.topic!==root&&r.topic.startsWith(root)&&cues[r.topic.slice(root.length)]?.test(s));
}
function choose(s,prev){
 const ids=[...new Set(s.match(/[剑弓矛盾拳炮黑杖刀斧炬骷][1-4]/g)||[])];
 if(ids.length>1)return;
 let id=ids[0]||(/弓短蓄/.test(s)?'弓':null);
 const previous=profiles.find(p=>p.topic===prev);
 if(!id&&previous&&/^(?:那|那么|这个|这套)?(?:怎么|如何|什么时候换|为什么选|没出|缺)?(?:海上风暴|海雷|骷髅耳环|耳环|转向|求援|海大|波塞冬之援)(?:呢|怎么办|怎么选|怎么用|怎么打)?$/.test(s)){
  const variants=subtopics(profiles,rootTopic(previous),s);
  if(variants.length===1)return variants[0];
 }
 // Recognize either word order without borrowing the wrong weapon from context.
 if(!id&&previous&&alt.test(s)&&s.length<=25){
  if(/^(?:那|如果|要是)?(?:已有|有|已经有|拿到了|拿到|缺|没有)/.test(s)&&explicitMissing(s,topicOf(previous)).size)id=previous.weapon;
  const subject=topicOf(previous).replace(/爹战|求援|转向|耳环|海雷$/,'');
  const body=s.replace(/^(?:那|如果|要是|假如)/,'');
  if((subject&&body.includes(subject)&&/^(?:没|拿不到|缺|换|[慧海猎冰雷酒爱战][普特投]|暴雨)/.test(body))||
     /^(?:没|拿不到|缺|不可终日|灭顶|血石|额外血石|暴雨|混沌|双刃|烈酒|慧冲|慧大)/.test(body)&&
     (body.match(component)||body.includes('混沌')))id=previous.weapon;
 }
 if(!id&&previous&&s.length<=28&&!/[剑盾弓拳矛炮杖斧刀炬骷]/.test(s)&&
   ((topicOf(previous)&&s.includes(topicOf(previous)))||/慧冲|慧大|混沌|烈酒|血石|双刃|灭顶|暴雨|爆裂|求援|本局|缺点|局限|短板|风险|特攻|普攻|冲刺|祝福|替代|爹战|首领|boss|特技|海大|暴击|锤|先拿|过渡|前期|后期|防御|走位/i.test(s)||/^(?:那|如果|这套|这个|要是)?(?:没出|拿不到|没有|怎么打|怎么练|怎么用|先选什么|注意什么|有什么坑|怎么操作|怎么配|怎么选|能换什么|怎么接)(?:怎么办|呢|啊)?$/.test(s))&&
   /^(?:那|如果|假如|这个|这套|要是|没|缺|先|能换|怎么|打|爹战|有|为啥|为什么|前期|后期|替代|要注意|换|慧冲|慧大|混沌|爆裂|灭顶|血石)/.test(s))id=previous.weapon;
 if(!id&&previous&&/^(?:那|这套)?有(?:什么|哪些)?(?:缺点|局限|短板|风险)(?:呢|吗)?$/.test(s))id=previous.weapon;
 if(!id)return;
 if(!ids.length&&previous){
  const subject=s.match(/双刃|暴雨|灭顶|烈酒|血石|爆裂|慧大|慧冲/)?.[0];
  if(subject&&!norm([previous.topic,...previous.parts].join('。')).includes(subject))return;
 }

 if(/(?:解锁|心锁|怎么获得|怎么触发|武器升级|加成多少|是什么|几级|伤害计算|稀有度|历史|全武器)/.test(s))return;
 let rows=profiles.filter(p=>p.weapon===id);
 const tags=[...new Set(s.match(/[慧海猎冰雷酒爱战][普特投]/g)||[])];
 if(tags.length>1)return;
 if(tags.length)rows=rows.filter(p=>p.topic.includes(tags[0]));
 if(!rows.length)return;
 const matches=rows.filter(p=>topicOf(p)&&s.includes(topicOf(p))).sort((a,b)=>b.topic.length-a.topic.length);
 if(matches.length>1&&!matches.every(p=>matches[0].topic.includes(topicOf(p))))return;
 let p=matches[0]||(!ids.length&&previous&&rows.includes(previous)?previous:null);
 if(!p&&rows.length===1&&(tags.length||id==='黑4'||id==='矛4'||id==='炮3'))p=rows[0];
 if(!p&&tags.length)p=rows.find(r=>topicOf(r)===tags[0]);
 if(!p)return;
 const root=rootTopic(p);
 const requested=subtopics(rows,root,s);
 if(requested.length>1)return;
 if(requested.length)return requested[0];
 if(alt.test(s))return rows.find(r=>r.topic===root)||p;
 return p;
}
// Pin both routes to the reviewed topic and BV. Text similarity is only a
// fallback for legacy rows or questions without a named tactic.
export function requestedBuild(question){
 const s=inventory(norm(question));
 const slots=[...new Set(s.match(/[慧海猎冰雷酒爱战][普特投]/g)||[])];
 const weapons=new Set(s.match(/[剑弓矛盾拳炮黑杖刀斧炬骷][1-4]/g)||[]);
 return {slot:slots[0],ambiguous:slots.length>1||weapons.size>1,alternative:alt.test(s)};
}
// Require the missing condition and an action in the same advice. A
// pickup timestamp elsewhere on a card cannot substantiate a fallback.
function conditionalAction(tip,part){
 const sentences=tip.replace(/。(?=替代(?:思路|练法))/g,'').split(/[。；！]/);
 const absence='(?:没拿到|没拿|没有|没出|没刷到|没见到|拿不到|缺少|缺了|缺|没|无)';
 const target='(?:额外)?'+part+'(?:击剑|入喉|之灾|回旋)?';
 const condition=new RegExp(absence+target+'|'+target+'(?:也|都)?'+absence,'g');
 const equipment='(?:'+component.source+'|[慧海猎冰雷酒爱战][普特投])';
 const next=new RegExp(absence+'(?:额外)?'+equipment+'|'+equipment+absence);
 const action=/架盾|举盾|挡|躲|走位|留盾|收盾|留冲刺|保留冲刺|撤离|退到|等安全|等敌人|等下一轮|少量装弹|分批用|分散挂|先练|先找|井里找|别为|别贪|先用|先拿(?!到|了)|优先|改用|改拿|换成|(?:改|换)[慧海猎冰雷酒爱战][普特投]|改走侧面|补强|强化普攻|普通突刺|飞盾穿过|补特攻|贴住|补求援|看剩余泉水/;
 return sentences.some(sentence=>{
  const text=inventory(norm(sentence)).replaceAll('波塞冬之援','海大');
  for(const match of text.matchAll(condition)){
   const tail=text.slice(match.index+match[0].length);
   // In “战特没拿到灭顶”, the verb belongs to the following boon.
   if(match[0].startsWith(part)&&new RegExp('^(?:额外)?'+equipment).test(tail))continue;
   const end=tail.search(next);
   if(action.test(end<0?tail:tail.slice(0,end)))return true;
  }
  return false;
 });
}
export function videoCoversPart(question,tip){
 const s=inventory(norm(question));
 const p=choose(s);
 if(!p)return false;
 const part=missingPart(s,p);
 if(part===null)return false;
 if(part==='双辅助')return conditionalAction(tip,'慧冲')&&conditionalAction(tip,'慧大');
 if(part===topicOf(p)){
  // A broad request for alternatives can use the whole topic. A named
  // missing core requires advice that works without that particular boon.
  if(!explicitMissing(s,part).has(part))return true;
 }
 return !part||conditionalAction(tip,part);
}
// Resolve the build before the question about a pickup. A component
// mentioned in the question must not select a different demonstration.
const pickupPart='静电释放|延展锐矛|三重刺击|致命还击|暴风骤雪|猎普|求援|浪如刀割|浪刀|骷髅耳环|奇美拉肉干|肉干|海雷|海上风暴|慧冲|慧大|双刃击剑|灭顶(?:之灾)?|烈酒入喉|不可终日|混沌乱舞|爆裂回旋|暴雨|额外血石|海大|耳环';
const pickupItems='(?:'+pickupPart+')(?:和(?:'+pickupPart+'))*';
const pickupText=q=>norm(q.replace(/[、，,跟与及]/g,'和'));
export function pickupPair(question){
 const parts=new Set(pickupText(question).match(new RegExp(pickupPart,'g'))||[]);
 return parts.size===2?[...parts].join('和'):null;
}
export const bothPickups=q=>/^(?:这|那)?(?:两个|两项|两种|俩)(?:都问|都是|都要|都想知道)$/.test(norm(q));
const pickupVerb='出没出|拿没拿到|拿没拿|选没选|没出|没拿到|没拿|没有|拿到|拿了|出了|出|拿|选了|选|有';
const pickup=new RegExp('(?:到底|真的|是不是|有没有|是否|有没)?(?:'+pickupVerb+')('+pickupItems+')(?:了)?(?:吗|么|嘛)?$');
const pickupFirst=new RegExp('('+pickupItems+')(?:最后|到底|这局|这把)?(?:出了没|出没出|拿没拿到|拿没拿|拿到了没|拿到了吗|出了吗|有没有出|有没有拿到)$');
const clockPosition=/(?:几分几秒|第几分钟|第几秒|几分钟)/;
const whenPicked='(?:第几层|哪一层|哪层|什么时候|何时|'+clockPosition.source+')(?:才|就)?(?:拿到|拿|补到|补|换上|换|选到|选|出)(?:的)?';
const timeBefore=new RegExp(whenPicked+'('+pickupItems+')(?:的)?(?:呢|啊)?$');
const timeAfter=new RegExp('('+pickupItems+')(?:是|在|是在)?'+whenPicked+'(?:呢|啊)?$');
const timeOnly=new RegExp('^(?:那|那么|原视频|原片|刚才那条|视频|这局|这把|作者|他|里|中|是|在)*'+whenPicked+'(?:呢|啊)?$');
const timingAdvice=/建议|推荐|应该|最好|适合|优先|一般|通常|我该|我要|比较好/;
export function omittedTime(question){
 const text=norm(question);
 if(!timeOnly.test(text))return false;
 if(clockPosition.test(text))return 'timestamp';
 return /的|这局|这把|视频|原片|作者|他|刚才那条/.test(text);
}
export function runQuestion(question){
 const s=pickupText(question);
 const timing=s.match(timeBefore)||s.match(timeAfter);
 if(timingAdvice.test(s))return null;
 if(timing&&(clockPosition.test(s)||/的|这局|这把|视频|原片|作者|他|刚才那条/.test(s))){
  const subject=s.slice(0,timing.index);
  const namedEarring=/^(?:骷髅)?耳环$/.test(timing[1])&&!/原视频|原片|这局|这把|刚才那条|上一条|本局|第一条视频/.test(subject);
  const profile=choose(subject+(namedEarring?'耳环':''));
  return {subject,part:timing[1],profile,timing:clockPosition.test(s)?'timestamp':true};
 }
 const front=s.match(pickupFirst);
 const match=front||s.match(pickup);
 if(!match||(!front&&!/(?:吗|么|嘛)$|有没有|是不是|是否|有没|出没出|拿没拿|选没选/.test(match[0])&&!/[?？]$/.test(question)))return null;
 const subject=s.slice(0,match.index);
 return {subject,part:match[1],profile:choose(subject)};
}
const barePickup=new RegExp('^(?:我说的是|我问的是|就是|指的是)?('+pickupItems+')(?:呢|啊)?$');
export function pickupReply(question){
 return question.length<=20?pickupText(question).match(barePickup)?.[1]:undefined;
}
export function pickupContext(question){
 const fact=runQuestion(question);
 if(fact)return fact.part;
 const s=norm(question);
 const parts=new Set(s.match(new RegExp(pickupPart,'g'))||[]);
 return alt.test(s)&&parts.size===1?[...parts][0]:null;
}
export function omittedPickup(question){
 return /^(?:那|那么)?(?:原视频|原片|第一条视频|刚才那条|上一条视频|这条视频|视频|他|作者|这局|这把|里|中|最后|到底)*(?:出了没|出没出|拿没拿到|拿没拿|拿到了没|拿到了吗|出了吗|有没有出|有没有拿到|有没有拿|选没选)$/.test(norm(question));
}
export function videoFollowup(question,context){
 if(!context||question.length>32)return null;
 const p=profiles.find(x=>x.topic===context.topic&&x.bv===context.bv);
 if(!p)return null;
 const fact=runQuestion(question);
 if(fact&&/^(?:那|那么)?(?:原视频|原片|第一条视频|刚才那条|上一条视频|视频|这局|这把|这条视频|作者|他|UP主|本局|里|中|实际|最后|到底|是|在)*$/i.test(fact.subject))return p.topic+'视频里'+question;
 const s=inventory(norm(question));
 if(!/^(?:那|那么|如果|要是|这套)?(?:没出|没拿到|没拿|拿不到|没刷到|没|没有|缺少|缺了|缺)(?:海雷|海上风暴|慧冲|慧大|双刃(?:击剑)?|灭顶(?:之灾)?|烈酒(?:入喉)?|不可终日|混沌乱舞|爆裂回旋|暴雨|额外血石|血石|海大|耳环)(?:怎么办|怎么打|怎么替代|换什么|呢|啊)?$/.test(s))return null;
 return rootTopic(p)+s+'视频笔记';
}
export function videoTopic(question){
 const s=inventory(norm(question));
 const p=choose(s);
 if(!p||missingPart(s,p)===null)return null;
 return {topic:p.topic,bv:p.bv,kind:alt.test(s)?'coach-alternative':'coach-summary'};
}
function backup(p,s){
 const top=p.topic;
 const part=missingPart(s,p);
 if(top==='盾三酒特求援'&&/海大|波塞冬之援|求援/.test(s))return '没有海大就留冲刺躲招，先用飞盾叠醉酒，再架盾等下一轮。别为了开求援硬贴首领。';
 if(top==='剑二慧普'&&part==='慧普'){
  return '没拿到神圣攻击时，不要正面冲进飞弹。可以先用心碎攻击挂虚弱，特攻起手后从侧面冲刺攻击，留一次冲刺撤离。';
 }
 if(top==='盾三酒特'&&part==='酒特'){
  return '没拿到醉酒乱舞时，别等醉酒叠层。可先换冰特减速，或用慧特反弹，让飞盾持续贴住目标。烈酒入喉的泉水增伤依然有用。';
 }
 if(top==='盾三慧特'){
  if(part==='双辅助')return '两项都缺时，先让飞盾压住远程怪，正面架盾挡飞弹，留冲刺躲近战。先补慧冲，慧大等有空位再考虑。';
  if(part==='慧冲'||(!part&&/慧冲/.test(s)))return '缺慧冲，先用架盾处理正面飞弹，保留冲刺躲近战。作者这局第三层才补到慧冲，前期不用为等它停下来。';
  if(part==='慧大'||/求援/.test(s)||(!part&&/慧大/.test(s)))return '没慧大就不要靠无敌硬换血。先把飞盾留在怪群里，自己正面举盾，等敌人收招再走位召回。';
  if(/混沌/.test(s))return '这局没拿混沌乱舞也能打。优先把盾留在目标身边延长命中时间，等怪移出范围再收盾。';
  return '如果没出慧特，可以改冰特减速控场，或用雷特配静电释放补伤害。两种都不能替飞盾反弹，正面飞弹要自己架盾挡。';
 }
 if(top==='盾三战特'){
  if(part==='不可终日')return '缺不可终日时先用痛苦诅咒挂厄运。有灭顶之灾就让飞盾多次命中同一目标，否则先穿怪群分散挂厄运。';
  if(part==='混沌乱舞'||/混沌/.test(s))return '没有混沌乱舞就少依赖特攻直伤。先给怪群挂厄运，遇到灭顶之灾再让飞盾贴住厚血怪叠加。';
  if(part==='战特')return '没拿到痛苦诅咒就无法靠特攻挂厄运。可以先用冰特减速或慧特反弹过渡，换到战特再考虑厄运强化。';
 }
 if(top==='盾三战特'&&part==='灭顶')return '没有灭顶之灾就先给多只怪挂厄运，不要把每次命中都当成一次结算。作者这局靠混沌乱舞补直伤。';
 if(top==='盾四酒投'&&part==='酒投')return '缺酒投时可换海投保范围，打首领再用普攻或求援补单体。海投与酒投的回收节奏不同，要重新练装弹时机。';
 return p.parts[4]+'。';
}
// Compare two known builds on the same weapon only. Never combine their
// slots into one strategy or claim that either is universally stronger.
export function compareBuilds(question){
 if(question.length>65)return null;
 const s=norm(question);
 const {game,cross}=scopeQuestion(question);
 if(cross||game===2||!/(对比|比较|哪个好|哪个更|怎么选|区别|还是)/.test(s))return null;
 if(block.test(question.replace(/对比|比较|哪个好|区别|还是/g,'')))return null;
 const m=s.match(/^(?:请问|帮我|一代|哈1|哈一|对比|比较)*([剑盾矛弓拳炮][1-4])的?([慧海猎冰雷酒爱战][普特投])(?:和|与|跟|还是|对比|比较|或)(?:\1)?([慧海猎冰雷酒爱战][普特投])(?:有|该|哪个|更|好|用|怎么|选|适合|新手|什么|区别|比较|对比|稳|强|些|打|吗|呢)*$/);
 if(!m||m[2]===m[3])return null;
 const pair=[m[2],m[3]].map(slot=>profiles.find(p=>p.weapon===m[1]&&topicOf(p)===slot));
 if(!pair.every(Boolean))return null;
 const lines=pair.map((p,n)=>(n===0?'第一套 · ':'第二套 · ')+p.topic+'：'+p.parts[1]+'。'+p.parts[2]+'。'+p.parts[5]+'。');
 const answer=['【一代】'+m[1]+' · 两套打法分开选',...lines,'参考：Mysterra · '+pair.map(p=>p.bv).join(' / ')].join('\n');
 return {tag:m[1],pair:pair.map(p=>p.topic),intent:'coach',answer,related:true,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'practice-comparison'}};
}
const citationTail=/^(?:数据来源|资料来源|出处|依据|来源|从哪查|根据什么|有证据)(?:是什么|是哪条|在哪里|在哪|的|呢|吗|啊|呀)*$/;
function cite(p){
 return {source:p.topic+' · Mysterra · '+p.bv+'。练习建议与原局选取分开看。'};
}
export function namedCoachSource(q,prior){
 if(!q||q.length>48||block.test(q))return null;
 const s=norm(q).replace(/^(?:那么|那|想问|请问)/,'');
 const m=s.match(/^(.+?)(?:的)?((?:数据来源|资料来源|出处|依据|来源|从哪查|根据什么|有证据).*)$/);
 if(!m||!citationTail.test(m[2]))return null;
 const scope=scopeQuestion(m[1]);
 if(scope.cross)return null;
 const subject=m[1].replace(/^(?:一代|二代|哈[12一二])/,'');
 const priorTopic=prior?.coachTopic||prior?.coachPair?.[0];
 const previous=profiles.find(p=>p.topic===priorTopic);
 const short=/^[慧海猎冰雷酒爱战][普特投]$/.test(subject);
 if(short&&!previous)return null;
 const name=short?previous.weapon+subject:subject;
 const p=profiles.find(r=>norm(r.topic)===name);
 if(!p||scope.game&&scope.game!==(p.weapon==='黑4'?2:1))return null;
 return cite(p);
}
// Only called with a same-user turn selected by the feedback ledger.
export function buildChoice(q,prior){
 const pair=prior?.coachPair;
 if(!pair||pair.length!==2||q.length>48||block.test(q))return null;
 const s=norm(q);
 const m=s.match(/^(?:那|那么|想问|请问)?(第一套|第二套|第1套|第2套|前者|后者|另一套|另外一套|另一个|[慧海猎冰雷酒爱战][普特投])(?:的)?(.*)$/);
 if(!m)return null;
 const [,name,tail]=m;
 const citation=citationTail.test(tail);
 if(tail&&!citation&&!/^(?:呢|(?:怎么|如何)(?:练|打|操作|走位|配装|配|搭配|选|用|过渡|起手|躲|接)|要注意什么|有什么(?:风险|坑|缺点|局限)|先拿什么|优先拿什么|什么时候拿|打(?:冥王|首领|boss)|爹战|为什么(?:这样打|这么选)|(?:没拿到|没出|缺|拿不到|没有)(?:慧冲|慧大|混沌乱舞|烈酒入喉|灭顶之灾|双刃击剑|血石)?(?:怎么办|怎么打)?)(?:呢|呀|啊|吗)?$/i.test(tail))return null;
 if(/[剑盾弓拳炮矛杖黑炬刀骷][1-4]|[慧海猎冰雷酒爱战][普特投]|哈[12一二]|[一二]代/.test(tail))return null;
 const sides=pair.map(t=>profiles.find(p=>p.topic===t));
 if(!sides.every(Boolean)||sides[0].weapon!==sides[1].weapon)return null;
 let n=sides.findIndex(p=>topicOf(p)===name);
 if(/^(第一套|第1套|前者)$/.test(name))n=0;
 if(/^(第二套|第2套|后者)$/.test(name))n=1;
 if(name.includes('另')){
  const selected=profiles.find(p=>p.topic===prior.coachTopic);
  const index=selected?pair.indexOf(rootTopic(selected)):-1;
  if(index<0)return {gap:'你想问第一套'+pair[0]+'，还是第二套'+pair[1]+'？'};
  n=1-index;
 }
 if(n<0)return null;
 const p=sides[n];
 if(citation)return cite(p);
 return {query:p.topic+(!tail||tail==='呢'?'怎么玩':tail.replace(/^如何/,'怎么'))};
}
export function comparisonContext(hit,prior){
 const pair=hit?.pair||prior?.coachPair;
 if(!pair)return undefined;
 if(hit.pair)return pair;
 const p=profiles.find(row=>row.topic===hit.topic);
 return p&&pair.includes(rootTopic(p))?pair:undefined;
}
export const automaticReload=s=>/自动(?:重新)?(?:装填|换弹|装弹)/.test(s.replace(/\s/g,''));
const reloadFollow=/^(?:那|那么|所以|还|我)?(?:自动(?:重新)?(?:装填|换弹|装弹)(?:能触发强化射击|怎么练)?|(?:必须|需要|要|一定要|得)(?:先)?打空(?:弹匣|弹夹|子弹)?(?:才能(?:装填|换弹))?|(?:满弹匣|满弹夹|满弹|子弹没打完)(?:时)?(?:能|可以)?(?:手动)?(?:装填|换弹|装弹)?|(?:正在)?(?:装填|换弹|装弹)(?:中|时|期间)(?:能|可以)?再按(?:一次)?)(?:吗|么|呢|啊)?$/;
const ammoHammer=/三发点射|无尽弹匣|高效上膛/g;
const luciferHammers=new Set(['无尽弹匣','破坏死光','三重死光','爆裂闪焰','地狱怒焰']);
const ammoPairNames=/高效上膛|三发点射|无尽弹匣|霰弹发射|连珠子弹|集火射击|最后一发|破坏死光|三重死光|爆裂闪焰|地狱怒焰|激光锤/g;
function hammerNames(text){
 return [...new Set(text.replaceAll('无尽弹夹','无尽弹匣').replaceAll('散弹发射','霰弹发射').match(ammoPairNames)||[])];
}
const hammerOrdinal='(?:前者|后者|第[一二12](?:把|个)(?:锤子?)?|那把|这把|其中一把)';
const swapHammer=new RegExp('^(?:那么|那)?(?:把|将)?(?:刚才的?)?('+ammoPairNames.source+'|'+hammerOrdinal+')(?:换成|改成|替换为|换为)('+ammoPairNames.source+')(?:呢|可以吗|能一起拿吗)?$');
const normalizeHammer=q=>norm(q).replaceAll('无尽弹夹','无尽弹匣').replaceAll('散弹发射','霰弹发射');
export function hammerReplacement(question,previous){
 const pair=previous?.hammerPair;
 if(!pair||question.length>30)return null;
 const text=normalizeHammer(question);
 const selection=previous.hammerTarget&&text.match(new RegExp('^(?:换掉|换|选)?('+ammoPairNames.source+'|'+hammerOrdinal+')(?:呢|吧)?$'));
 const swap=selection?['',selection[1],previous.hammerTarget]:text.match(swapHammer);
 if(!swap)return null;
 const [,name,to]=swap;
 const index=/^(?:前者|第[一1])/.test(name)?0:/^(?:后者|第[二2])/.test(name)?1:-1;
 const from=index>=0?pair.order?.[index]:name;
 if(!from||/^(?:那把|这把|其中一把)$/.test(name)){
  const [a,b]=pair.order||[pair.base,pair.other];
  return {target:to,gap:'要换掉第一把'+a+'，还是第二把'+b+'？'};
 }
 const kept=from===pair.base?pair.other:from===pair.other?pair.base:null;
 if(!kept)return {target:to,gap:from+'不在刚才的组合里。要换掉'+pair.order[0]+'还是'+pair.order[1]+'？'};
 if(kept===to||from===to)return {gap:'刚才的组合里已经有'+to+'了。请指定一把不同的锤子。'};
 const query=(pair.gun||'')+kept+'和'+to+'能一起拿吗';
 return ammoPairAnswer(query)?{query,index,from,to}:{gap:'暂时没有核实'+kept+'和'+to+'能否同时拿。'};
}
export function hammerPairFollowup(question,previous,swap=hammerReplacement(question,previous)){
 const pair=previous?.hammerPair;
 if(!pair||question.length>30)return null;
 if(swap)return swap.query||null;
 const s=normalizeHammer(question);
 const change=s.match(/^(?:那|那么)?(?:换成|换回|改成|换)?(炮[1-4])(?:呢|也一样吗|能一起拿吗|能出吗)$/);
 if(change)return change[1]+pair.base+'和'+pair.other+'能一起拿吗';
 const item=s.match(/^(?:那|那么)?(?:换成|改成|换回|换)?(.+?)(?:呢|也一样吗|能一起拿吗|能出吗)$/)?.[1];
 if(!item||item===pair.base||!hammerNames(item).includes(item))return null;
 // Only carry over a known anchor. An unsupported replacement should
 // not turn into a standalone explanation of the previous hammer.
 const query=(pair.gun||'')+pair.base+'和'+item+'能一起拿吗';
 return ammoPairAnswer(query)?query:null;
}
function rerollRepeat(s,menu,previous){
 const topic=menu||previous;
 if(!topic||/门奖励|房间奖励|换房|下个房间|下次遇到|下一局|祝福池|再获得|紫骰|逆天改命/.test(s))return null;
 const repeat=/重复|回来|重现|再出现|还会出现|再刷到|刷回|全换|全部换|重新出现|一样的/.test(s);
 if(!repeat)return null;
 const purchase=/买过|买了|买走|买掉|已购/.test(s);
 const sale=/卖掉|卖了|卖过|已卖|净化掉|没卖|未卖/.test(s);
 if(purchase&&topic!=='卡戎之井'||sale&&topic!=='净化池')return null;
 if(!/重掷|重投|刷新|绿骰/.test(s)&&!purchase&&!sale&&
    !(previous&&/^(?:那|所以)?(?:之前的|原来的|剩下的|旧的)?(?:选项|商品|祝福)?(?:还会|会|能|可能)?(?:重复|再出现|回来|全换)(?:吗|呢)?$/.test(s)))return null;
 if(topic==='卡戎之井'){
  return '卡戎之井买过的商品会从当前列表移除，重掷时若仍符合条件，就有可能再次出现。井里还有商品时，会从剩余商品中随机排除一项，其他商品可能重复。';
 }
 if(topic==='净化池'){
  if(sale&&!/没卖|未卖/.test(s))return '净化池里已经卖掉的祝福不再由你持有，不能靠重掷找回。重掷只会重新挑选当前持有且可出售的祝福。';
  return '净化池有剩余候选且当前列表非空时，重掷会从当前选项中随机排除一项，其他没卖的祝福可能重复。';
 }
 if(topic==='祝福'||topic==='石榴')return topic+'重掷会从原选项中随机排除一项，其他符合条件的选项仍可能重复。';
 if(topic==='混沌')return '混沌重掷会重新组合临时惩罚和永久祝福，原来的效果仍可能重复。';
 return null;
}
export function rerollAnswer(question,previous){
 const {game,cross}=scopeQuestion(question);
 if(game===2||cross||question.length>60||/截图|视频|攻略|群友|群文件|模组|mod|概率|掉率|推荐|怎么点|几热|几级|混沌乱舞/i.test(question))return null;
 const s=norm(question);
 const explicit=/重掷|重投|绿骰|紫骰|铜唇铁舌|逆天改命|命运说服|[绿紫]roll/i.test(s);
 const well=/卡戎之井|卡戎的井|井商店/.test(s);
 const pool=/净化池|净化之池|卖祝福/.test(s);
 const shelf=/货架|卡戎商店|商店/.test(s)&&!/买.*(?:祝福|石榴|锤子)/.test(s);
 const menus=/祝福|石榴|锤子|混沌|卡俄斯|之锤/.test(s);
 const previousMenu=previous?.rerollMenu||previous?.hammerSlots;
 const shared=/共用|共享|一起涨价|一起加价|分开算|一起算/.test(s)&&
  (/骰子|绿骰|重掷|重投/.test(s)||previous?.rerollMenu&&/^(?:那|在)?同一?房间(?:会)?一起(?:涨价|加价)吗$/.test(s));
 const menu=well?'卡戎之井':pool?'净化池':shelf?'商店':/锤子|之锤/.test(s)?'锤子':/混沌|卡俄斯/.test(s)?'混沌':/石榴/.test(s)?'石榴':/祝福/.test(s)?'祝福':null;
 const selling=previous?.rerollMenu==='净化池'&&/卖掉|卖过|卖了|没卖|已卖/.test(s)&&!well&&!shelf;
 const repeatTopic=selling?'净化池':menu||previous?.rerollMenu;
 const repeated=rerollRepeat(s,repeatTopic,previous?.rerollMenu);
 const follow=previous?.rerollMenu&&/^(?:那|那么)?(?:祝福|锤子|混沌|混沌祝福|卡俄斯|石榴|力量石榴|卡戎之井|卡戎商店|商店|净化池)(?:呢|也行吗|也可以吗)$/.test(s);
 const lock=/审批流程|精简流程|锁住|锁的|封锁|禁用/.test(s)&&/变吗|改变|换位置|重掷|重投|会变|重新随机/.test(s);
 const cost=previous?.rerollMenu&&/^(?:那|那么)?(?:第[一二三123]次|再来一次|再掷一次)(?:呢|多少|多少钱|几颗|花几颗|要多少|要几颗)$/.test(s);
 if(!repeated&&!shared&&!explicit&&!follow&&!cost&&!(lock&&previous?.rerollMenu))return null;
 if(!repeated&&!shared&&!menu&&!cost&&!lock&&!/^(?:那|那么|所以)?(?:能|能不能|可以|可不可以|为什么|为啥|怎么)?(?:没有|没|不能|用|用不了)?(?:绿骰|紫骰|铜唇铁舌|逆天改命|命运说服|[绿紫]roll)?(?:重掷|重投)?(?:按钮|选项)?(?:呢|吗|几颗|多少钱|花几颗)?$/i.test(s))return null;
 const relative=shared&&/^(?:那|那么)?(?:和|跟|与)/.test(s);
 if(relative&&!previous?.rerollMenu)return null;
 const topic=repeated?repeatTopic:relative?previousMenu:menu||previousMenu;
 if(!['锤子','祝福','混沌','石榴','卡戎之井','净化池','商店'].includes(topic))return null;
 if(shared&&!previous?.rerollMenu&&!well&&!pool&&!menus)return null;
 if(shared&&/紫骰|逆天改命|紫roll/i.test(s))return null;
 const purple=/逆天改命|紫骰|紫roll/i.test(s);
 let body;
 if(repeated)body=repeated;
 else if(lock&&(topic==='卡戎之井'||topic==='净化池')){
  body=topic+'不使用审批流程的随机锁栏规则。重掷会重新生成'+(topic==='净化池'?'可出售的祝福。':'商品列表。');
 }else if(shared&&topic!=='锤子'&&topic!=='商店'){
  body='祝福、石榴、混沌、卡戎之井和净化池共用本局的绿骰余额，加价分开算。同一房间里，井和净化池分别按各自的菜单累计，祝福等按每份奖励累计。';
 }else if(topic==='商店'){
  body='卡戎商店的货架不能用绿骰整排重掷。卡戎之井可以重掷商品，商店买到的祝福也能在允许重掷的升级菜单里单独重掷。';
 }else if(topic==='卡戎之井'||topic==='净化池'){
  body=topic+'可用铜唇铁舌（绿骰）重掷'+(topic==='净化池'?'可出售的祝福':'商品')+'。同一房间内该菜单首次花1颗，第2次花2颗，第3次花3颗。';
  if(topic==='净化池')body+='如果没有剩余的可出售祝福可供替换，就不能重掷。';
  if(/不能|为什么|按钮|用不了/.test(s))body+='还要检查是否选了绿骰，以及余额是否足够。';
 }else if(topic==='锤子')body='锤子升级菜单不能用铜唇铁舌重掷。审批流程锁住的锤子栏位也不能靠绿骰重开。';
 else if(lock)body=topic+'菜单重掷后，审批流程会重新随机决定锁住的栏位，可能仍是原位置。契约限制的可选数量上限不变。';
 else if(/没.*按钮|为什么|为啥|用不了/.test(s))body=topic+'菜单要先选镜子里的铜唇铁舌。剩余候选不足、奖励被指定时可能没有按钮。骰子不够也不能重掷。';
 else body=topic+'升级菜单可用铜唇铁舌（绿骰）重掷。首次花1颗，同一份奖励第2次花2颗，第3次花3颗。换一份奖励重新从1颗算，前提是有可重掷的选项。';
 if(purple)body='逆天改命（紫骰）重掷的是出口房间奖励。'+body;
 const answer='【一代】重掷规则\n'+body;
 return {tag:'铜唇铁舌',intent:'verified',rerollMenu:topic,answer,related:true,
  evidence:{grounded:true,game:1,chars:answer.length,retrieval:'reroll-menu'}};
}
export function hammerSlots(question,previous){
 const {game,cross}=scopeQuestion(question);
 if(game===2||cross||question.length>62||/截图|视频|名人堂|资料|攻略|群友|群文件|模组|mod|概率|掉率|热度|几热|加热|推荐|怎么点/i.test(question))return null;
 const text=normalizeHammer(question);
 const pact=/审批流程|精简流程/.test(text);
 const menu=/锤子|锤池|锤选项|之锤|锤的选项/.test(text);
 const prior=previous?.hammerSlots;
 const follow=prior&&/^(?:所以|那|那么)?(?:(?:[012零一二两]级|不开|开满|满级)(?:呢|能选几个|有几项)?|(?:锤子池|锤池|候选池)变小了吗|是随机的吗|为什么不能选)$/.test(text);
 const shop=/卡戎商店|商店|货架/.test(text);
 if(/稀有度|价格|涨价|折扣|刷新次数|重投|重掷|骰子|卖祝福回血/.test(text))return null;
 const shelf=shop&&/少卖|少了|商品|货架|库存/.test(text);
 const subject=shelf?'商店':menu?'锤子':/混沌(?!乱舞|射击|攻击)|卡俄斯/.test(text)?'混沌':/石榴/.test(text)?'石榴':/祝福/.test(text)?'祝福':shop?'商店':null;
 const switchMenu=prior&&/^(?:那|那么)?(?:祝福|混沌祝福|石榴|力量石榴|混沌|卡俄斯|锤子|卡戎商店|商店)(?:呢|也一样吗|也会少吗|会少卖东西吗|有影响吗)$/.test(text);
 const absent=/没(?:有)?出现|刷不到|没刷到|不出/.test(text);
 const choice=/能选|可选|选项|几选几|禁用|不能选|选不了|灰色|锁住/.test(text);
 if(!follow&&!switchMenu&&!(pact&&(subject||hammerNames(text).length&&absent))&&!(menu&&choice&&/为什么|为啥|怎么|只有|只能|少了|几项|几个|几选几/.test(text)))return null;
 const topic=subject||(follow&&typeof prior==='string'?prior:'锤子');
 const weapon=text.match(/炮[1-4]/)?.[0];
 const head='【一代】'+(weapon?weapon+' · ':'')+'审批流程';
 let body;
 const slots='生成3项时，未开启可选3项，1级可选2项，2级可选1项。随机禁用部分栏位，实际可选数也受已生成项数限制。';
 if(topic==='商店'){
  body='审批流程不会直接减少卡戎商店货架上的商品。买下祝福或石榴后，若弹出升级菜单，能选的栏位才会受限。'+slots;
 }else if(topic==='石榴'){
  body='审批流程不会扣掉石榴提升的等级。石榴升级菜单的可选项会减少。'+slots+'直接随机升级、没有选择菜单时，不涉及锁栏位。';
 }else if(topic==='混沌'||topic==='祝福'){
  body=(shop?'商店买下的':'')+topic+'也受审批流程影响。'+slots;
 }else if(absent){
  body='锤子升级没有出现，先检查武器形态、前置和互斥条件。即使符合条件，也可能没被随机抽到。审批流程会把已出现的选项锁住。';
 }else if(/池变小|随机/.test(text)){
  body='锤子的候选先按形态和互斥条件筛选，再从生成的选项中随机禁用相应栏位。审批流程不会直接把某把锤子移出候选池。';
 }else{
  body='锤子菜单'+slots;
  if(!pact&&!follow&&!switchMenu)body+='如果只显示两项，没有被锁的选项，单凭数量无法断定开了契约。';
 }
 const answer=head+'\n'+body;
 return {intent:'verified',tag:'审批流程',hammerSlots:topic,answer,related:true,
  evidence:{grounded:true,game:1,chars:answer.length,retrieval:'hammer-slots'}};
}
const eligibilityQuestion=/^(?:所以|那|那么|请问|还|这两个|这两把|这俩|到底|锤子|的)*(?:(?:为什么|为啥|怎么)(?:一直|总是|总|老是)?(?:刷不到|拿不到|不出|出不了|没出)|(?:还要|要|需要|还需要|有什么|有哪些|还有什么|有啥|什么)?(?:满足)?(?:哪些|什么)?(?:前置条件|前置|前提|条件))(?:呢|呀|啊|吗)?$/;
export function hammerEligibility(question,previous){
 if(question.length>50||scopeQuestion(question).cross||scopeQuestion(question).game===2)return null;
 const s=normalizeHammer(question).replace(/^(?:哈迪斯1|哈迪斯一代|哈一|哈1|一代)/,'');
 const names=hammerNames(s);
 const gun=s.match(/炮[1-4]/)?.[0];
 let rest=gun?s.replace(gun,''):s;
 for(const name of names)rest=rest.replace(name,'');
 if(names.length===2)rest=rest.replace(/和|跟|与|加/,'');
 rest=rest.replace(/((?:一直|总是|总|老是)?(?:刷不到|拿不到|不出|出不了|没出))是?(为什么|为啥)$/,'$2$1');
 if(!eligibilityQuestion.test(rest)||names.length>2)return null;
 const prior=!gun&&!names.length?previous:null;
 const pair=prior?.hammerPair;
 const items=pair?.order||names;
 const tag=gun||pair?.gun||prior?.reload;
 const item=items[0]||prior?.reloadHammer;
 if(!item||item==='最后一发'&&items.length===1&&!/锤子/.test(s))return null;
 const lookup=items.length===2?ammoPairAnswer((tag||'')+items.join('和')+'能同时选吗'):null;
 let body,available=false;
 if(items.length===2){
  if(!lookup)return null;
  if(lookup.compatibility!=='open')body=lookup.ruleText;
  else {
   body='炮四（路西法形态）才能拿'+items.join('和')+'，这两把没有直接互斥。';
   if(items.includes('无尽弹匣'))body+='已拿破坏死光就不会再出无尽弹匣。';
   if(items.includes('破坏死光'))body+='已拿无尽弹匣就不会再出破坏死光。';
   available=true;
  }
 }else if(luciferHammers.has(item)){
  body=item+'是炮四专属，先确认用的是路西法形态。';
  if(item==='无尽弹匣')body+='已拿破坏死光就会被排除。';
  if(item==='破坏死光')body+='已拿无尽弹匣就会被排除。';
  available=!tag||tag==='炮4';
 }else if(item==='三发点射'){
  body='三发点射不适用于炮四。炮一到炮三先检查是否已拿霰弹发射或连珠子弹，这两把都和三发点射互斥。';
  available=tag!=='炮4';
 }else if(['高效上膛','集火射击','最后一发'].includes(item)){
  body=item+'未列入本机一代原版锤子池，正常选锤时不会刷出。';
 }else return null;
 if(available)body+='已拿过的升级也会被排除。剩下的候选还要随机抽取，符合条件也不保证出现。';
 const answer='【一代】'+(tag||'狮鹫坚炮')+' · 选锤条件\n'+body;
 return {...lookup,tag:tag||'炮类锤子',intent:'verified',eligibility:item,related:true,answer,
  evidence:{grounded:true,game:1,chars:answer.length,retrieval:'hammer-eligibility'}};
}
const chanceFollow=/^(?:所以|那|那么|这俩|这两个|这两把|一起|同时|这套组合)*(?:一定能刷到|一定刷得到|能刷到|能不能刷到|刷得到|必出|保证能出|一定出|概率|掉率|出现率|几率|刷新概率|刷到的概率|一起出的概率)(?:是|有)?(?:多少|多高|大不大)?(?:吗|呢|啊)?$/;
export function hammerChanceAnswer(question,previous){
 if(question.length>88||/暴击|触发|眩晕|闪避|伤害|统计|样本|胜率|截图|群友|群文件|视频|攻略|模组|mod/i.test(question))return null;
 const text=normalizeHammer(question);
 let query;
 if(previous?.hammerPair&&chanceFollow.test(text)){
  const {gun,order}=previous.hammerPair;
  query=(gun||'')+order.join('和')+'能同时选吗';
 }else{
  if(hammerNames(text).length!==2||!/概率|掉率|出现率|几率|一定刷得到|一定能刷到|能刷到|必出|保证能出/.test(text))return null;
  query=text.replace(/概率|出现率/g,'')+'能同时选吗';
 }
 const hit=ammoPairAnswer(query);
 if(!hit)return null;
 const {base,other}=hit.hammerPair;
 const body=hit.compatibility==='open'
  ?'炮四的'+base+'和'+other+'没有直接互斥，但不能保证同一局刷到。仅凭兼容条件无法算出具体掉落概率。'
  :hit.ruleText+'单把锤子的出现概率无法从组合限制推算。';
 const answer='【一代】狮鹫坚炮 · 锤子获取\n'+body;
 return {...hit,answer,evidence:{...hit.evidence,chars:answer.length}};
}
export function ammoPairAnswer(question){
 if(question.length>88||block.test(question)||/视频|B站|UP主|Mysterra|模组|mod|概率|出现率/i.test(question))return null;
 const {game,cross}=scopeQuestion(question);
 const s=norm(question);
 if(game===2||cross||requestedBuild(s).ambiguous||/[剑矛盾弓拳刀斧黑杖骷炬][1-4]/.test(s))return null;
 if(!/互斥|冲突|兼容|一起|同时|能拿|能出|能选|可以拿|能不能搭/.test(s))return null;
 const pair=hammerNames(s);
 if(pair.length!==2)return null;
 const gun=s.match(/炮[1-4]/)?.[0];
 const burst=pair.includes('三发点射');
 const endless=pair.includes('无尽弹匣');
 const base=burst?'三发点射':endless?'无尽弹匣':pair[0];
 const other=pair.find(name=>name!==base);
 let body,compatibility='blocked';
 if(burst&&endless)body='三发点射和无尽弹匣不能同时拿。无尽弹匣是炮四专属，三发点射排除了炮四。';
 else if(burst&&['霰弹发射','连珠子弹','集火射击','最后一发'].includes(other)){
  if(other==='最后一发'&&!/互斥|冲突|兼容|一起拿|同时选|同时拿|最后一发锤/.test(s))return null;
  body='三发点射和'+other+'明确互斥，不能同时选。';
  if(['集火射击','最后一发'].includes(other)){compatibility='unlisted';body+=other+'也未列入本机原版锤子池。';}
  if(gun==='炮4')body+='炮四本身也不能拿三发点射。';
 }else if(pair.every(name=>luciferHammers.has(name))||(endless&&other==='激光锤')){
  if(gun&&gun!=='炮4')body='炮'+digits[Number(gun[1])-1]+'不能拿'+base+'和'+other+'这套组合。'+base+'是炮四专属。';
  else if(other==='激光锤'){compatibility='ambiguous';body='炮四要看具体锤名。无尽弹匣与破坏死光互斥。和三重死光或爆裂闪焰没有直接互斥。';}
  else if(endless&&other==='破坏死光')body='炮四的无尽弹匣和破坏死光明确互斥，不能同时选。';
  else {compatibility='open';body='炮四的'+base+'和'+other+'没有直接互斥。能否刷到还要看其他条件。';}
 }else return null;
 const answer='【一代】狮鹫坚炮 · 锤子组合\n'+body;
 return {tag:'炮类锤子',intent:'verified',compatibility,ruleText:body,hammerPair:{gun,base,other,order:pair},hammerSource:burst&&endless?'both':burst?'burst':'endless',
  answer,related:true,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'hammer-pair'}};
}
function hammerReload(tag,hammer){
 const lucifer=tag==='炮4';
 if(hammer==='高效上膛')return '高效上膛有技能定义，但本机一代原版锤子池没有列入它。炮三还与它明确互斥，不能靠冲刺补弹来规划这套打法。';
 if(hammer==='无尽弹匣'){
  if(!lucifer)return '无尽弹匣是炮四专属，其他炮形态不能拿。它让光束弹药无限，但持续命中不再递增伤害。';
  return '无尽弹匣让炮四光束弹药无限，不用打空，也不需要靠换弹续射。代价是持续命中不再递增伤害。';
 }
 if(lucifer)return '炮四不能拿三发点射。路西法形态对应的无限弹药锤子是无尽弹匣，代价是光束持续命中不再递增伤害。';
 const burst='三发点射让普攻一次连射三发，不需要靠换弹补充弹药。';
 if(tag==='炮3')return burst+'它不会自动触发强化射击。想强化下一发普攻，仍要手动装填。';
 return burst+(tag==='各炮形态'?'炮四不能拿这项升级，炮三仍需手动装填来强化下一发。':'');
}
export function reloadFollowup(question,previous){
 if(!previous||question.length>32)return null;
 const s=norm(question);
 if(previous.reload){
  const hammer=previous.reloadHammer||'';
  if(/^(?:那|那么)?(?:三发点射|无尽弹匣|高效上膛)(?:呢|也一样吗)$/.test(s))return previous.reload+s;
  const follow=previous.reloadMode==='automatic'?'自动换弹呢':previous.reloadMode==='repeat'?'装填中能再按一次吗':'满弹匣能手动装填吗';
  if(/^(?:那|那么)?(?:其他|其它|别的)炮(?:形态)?(?:呢|啊)?$/.test(s))return '各炮形态'+hammer+follow;
  const next=s.match(/^(?:那|那么)?(炮[1-4])(?:呢|也一样吗)$/);
  if(next)return next[1]+hammer+follow;
 }
 const cannon=previous.reload||((previous.coachTopic==='炮三狙击'||previous.videoContext?.topic==='炮三狙击')?'炮3':null);
 return cannon&&reloadFollow.test(s)?cannon+(previous.reloadHammer||'')+question:null;
}
export function reloadAnswer(question){
 if(typeof question!=='string'||question.length>88||block.test(question)||/视频|B站|UP主|Mysterra/i.test(question))return null;
 const {game,cross}=scopeQuestion(question);
 const s=norm(question).replaceAll('无尽弹夹','无尽弹匣');
 const tag=s.match(/炮[1-4]/)?.[0]||(s.startsWith('各炮形态')?'各炮形态':null);
 if(cross||game===2||!tag||requestedBuild(s).ambiguous)return null;
 if(/多久|几秒|多少|时间|速度|走位|每秒|伤害|DPS|弹匣容量|弹夹容量/i.test(s))return null;
 const mentions=[...new Set(s.match(ammoHammer)||[])];
 if(mentions.length>1||hammerNames(s).length>1)return null;
 const hammer=mentions.length&&!/(?:不拿|没拿到|没拿|没有|不选|没出|不用)(?:三发点射|无尽弹匣|高效上膛)/.test(s)?mentions[0]:null;
 const rule=aspects1[tag];
 const special=tag==='炮3';
 const repeat=/(?:装填|换弹|装弹)(?:中|时|期间).{0,6}(?:再按|重复|再换|再装填)/.test(s);
 const reloadMode=automaticReload(s)?'automatic':repeat?'repeat':'manual';
 let body;
 if(hammer){
  if(!/换弹|装弹|装填|打空|强化射击|弹药|满弹|能拿|能出|能选|可以拿|互斥|呢$/.test(s))return null;
  body=hammerReload(tag,hammer);
 }else if(!rule){
  body=reloadMode==='automatic'?'炮一、炮二、炮四都没有炮三的强化射击效果。炮三也要手动装填，自动换弹不能触发。':
       repeat?'四种形态都一样，装填中再按一次不会重新开始装填。':
       '炮一、炮二、炮四在满弹匣时不能手动装填，先消耗弹药即可，不用打空。炮三是例外，满弹匣也能手动装填来强化下一发普攻。';
 }else if(automaticReload(s)){
  body=special?'自动换弹不能触发强化射击。'+rule.mechanic+'\n'+rule.tip:
   '这个形态没有炮三的强化射击效果，自动换弹和手动装填都不会触发它。手动装填要先消耗弹药。';
 }else if(repeat){
  body='装填中再按一次不会重新装填。'+(special?'等装填完成，再打出强化弹。':'等装填完成再开火。');
 }else if(/打空|满弹|子弹没打完/.test(s)&&
         (reloadFollow.test(s.replace(tag,''))||/装填|换弹|装弹|强化射击|强化弹/.test(s))){
  body=special?'不用打空弹匣。炮三即使满弹匣也可以手动装填，下一发普攻会强化。正在装填时不能重复触发。':
   '不用打空弹匣。满弹匣时不能手动装填，先消耗一些弹药就能换弹。正在装填时重复按键不会重新开始。';
 }else return null;
 const answer='【一代】'+(rule?'炮'+digits[Number(tag[1])-1]+' · '+rule.name:'狮鹫坚炮 · 装填规则')+'\n'+body;
 return {tag,reloadMode,reloadHammer:hammer,intent:'verified',answer,related:true,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'aspect-reload'}};
}
export function coachAnswer(question,previous){
 if(typeof question!=='string'||question.length>88||block.test(question))return null;
 const {game,cross}=scopeQuestion(question);
 if(cross)return null;
 const s=inventory(norm(question)).replace(/^(?:请问|我|如果我|那我)/,'');
 if(automaticReload(s))return reloadAnswer(question);
 if(!ask.test(s)&&!risk.test(s)&&!alt.test(s)&&!(previous&&/呢$|怎么走位|注意什么|先选|能换/.test(s)))return null;
 const p=choose(s,previous);
 if(!p)return null;
 if(missingPart(s,p)===null)return null;
 const g=p.weapon==='黑4'?2:1;
 if(game&&game!==g)return null;
 const [take,why,play,timing,planB,limit]=p.parts;
 const head='【'+(g===2?'二':'一')+'代】'+p.topic;
 let lines;
 if(p.topic==='盾三慧特'&&/^(?:那|这个)?慧[冲大]呢$/.test(s)){
  lines=[s.includes('慧冲')?'神圣冲刺负责换位时反弹飞弹。先保慧特输出。':'雅典娜之援留给危险窗口，不用开局强求。这局第三层才拿到。',backup(p,s)];
 }else if(alt.test(s)){
  const part=missingPart(s,p);
  const changedCore=part==='慧普'||part==='酒特'||part==='酒投'||part==='战特';
  lines=['替代建议：'+backup(p,s)];
  if(!changedCore)lines.push('注意：'+limit+'。');
 }
 else if(risk.test(s))lines=[limit+'。',play+'。',planB+'。'];
 else if(when.test(s))lines=[timing+'。','核心：'+take+'，'+why+'。','过渡建议：'+planB+'。'];
 else lines=[take+'，'+why+'。','操作：'+play+'。',timing+'。','备选：'+planB+'。','注意：'+limit+'。'];
 const answer=[head,...lines,'参考：Mysterra · '+p.bv+(p.stamp?' · '+Math.floor(p.stamp/60)+':'+String(p.stamp%60).padStart(2,'0'):' · 投稿说明')+'（玩家经验，备选为练习建议）'].join('\n');
 return {tag:p.topic,topic:p.topic,intent:'coach',related:true,answer,evidence:{grounded:true,game:g,chars:answer.length,retrieval:'practice-profile'}};
}
