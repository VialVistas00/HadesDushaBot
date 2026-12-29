import {missedTarget,excludedForms} from './v313-focus.js';
import { normalizeDifficulty } from './v3-intent.js';
import { SENSITIVE_RE, normalizeSensitiveText } from './sensitive.js';

// Output dimensions are 0..100. "accuracy" measures agreement with explicit
// constraints and evidence metadata, not independent verification of game facts.
// Only stable issue codes leave this module. Never emit the inspected text.
const normalize = value => normalizeSensitiveText(typeof value === 'string' ? value : '').trim();
// Check before any candidate can enter a QQ send queue. Never echo the match.
export function containsContact(value) {
  const text=normalize(value).replace(/[\p{Cf}\s]/gu,'');
  return /@|(?:[a-z0-9._%+-]+)(?:\[at\]|\(at\))[a-z0-9.-]+\.[a-z]{2,}|(?:联系(?:我|方式)?|手机号?|电话|QQ号?|邮箱|微信号?|住址|身份证号?|家庭地址|学号)[:=是为]|(?:^|\D)(?:\+?86[-.]?)?1[3-9](?:[-.]?\d){9}(?!\d)|\d{9,}|https?:\/\//iu.test(text);
}
const compact = s => s.replace(/[\s\p{P}]+/gu, '').toLowerCase();
const forms = new Map([
  ['贝奥武夫','盾4'], ['喀戎','弓2'], ['赫拉弓','弓3'], ['亚瑟剑','剑4'],
  ['关羽矛','矛4'], ['关刀','矛4'], ['罗摩弓','弓4'], ['路西法炮','炮4']
]);
const digits = n => String('一二三四'.includes(n) ? '一二三四'.indexOf(n)+1 : +n);
const runTotals = /匹配\s*(\d+)\s*局\s*\(一代\s*(\d+)\s*,二代\s*(\d+)\s*\)/;

function facts(text, run = false, askBest = false) {
  const games = new Set(), weapons = new Set(), units = new Set(), levels = [];
  // A zero-count edition in a valid run histogram isn't a matched edition.
  // Leave mixed/invalid totals and every detail line available for checking.
  if(run) text=text.replace(runTotals,(header,total,one,two)=>{
    if(+total>0&&+total===+one&&+two===0)return '一代';
    if(+total>0&&+total===+two&&+one===0)return '二代';
    return header;
  });
  // "杜莎BD2代" labels a revision of an original-game guide, not Hades II.
  const clean = normalizeDifficulty(text).replace(/(?:bd|配装图|攻略集)\s*第?[一二12]代/gi,' ')
    .replace(/([剑矛盾弓拳炮杖刀斧炬骷黑])\s+(?=\d{1,2}(?:热|恐惧))/gu,'$1·')
    .replace(/(?:哈迪斯|黑帝斯|哈|\bhades)\s*(II|I|[一二12])(?![A-Za-z0-9])|(?<![0-9a-z])([一二12])代(?![价码])/gi,
    (_, a, b) => {
      games.add(/^(II|2|二)$/i.test(a||b) ? 2 : 1);
      return ' ';
    }).replace(/([剑矛盾弓拳炮杖刀斧炬黑骷])\s*([一二三四1-4])(?!\d(?:热|恐惧)|[层段次秒把级发阶号套点个场局轮])/gu,
    (_, family, n) => {
      weapons.add(family + digits(n));
      return ' ';
    });
  for (const [name, id] of forms) if (clean.includes(name)) weapons.add(id);
  // On results screens, contemporaneous difficulty and PB are different fields.
  // Scope a qualifier to the current clause so a second run remains independent.
  for (const m of clean.matchAll(/(?<![\d.])(\d{1,3})\s*(热度?|恐惧)|(?:热度|恐惧)\s*[:为]?\s*(\d{1,3})(?!\d)/gu)) {
    if(run) {
      const label=clean.slice(Math.max(0,m.index-18),m.index).split(/[，,。;；\n]/).at(-1);
      const last=Array.from(label.matchAll(/最佳|个人最高|本局|本次|已使用/g)).at(-1)?.[0];
      if(last && /最佳|个人最高/.test(last)!==askBest) continue;
    }
    const value = +(m[1] ?? m[3]);
    levels.push(value);
    units.add(m[0].includes('恐惧')?2:1);
    games.add(m[0].includes('恐惧') ? 2 : 1);
  }
  return {games,weapons,levels,units};
}
function single(set) { return set.size === 1 ? set.values().next().value : null; }
function disagrees(expected, actual, meta) {
  const target = single(expected);
  if (target == null) return false;
  return actual.size ? !actual.has(target) : meta != null && meta !== target;
}
const noResults = /账[册本][里上]?(?:暂时|还)?没|没对上号|不敢打包票|资料库(?:里)?(?:没有|缺)|原文(?:里)?没写|(?:没能|没有|没)(?:找|查|翻)到(?:[^。！？]{0,15}(?:资料|记录|依据|具体|条目|信息))|还没查到|(?:我|暂时)(?:还)?(?:没找着|给不出|真不知道|查不到)|没有符合条件的记录|没(?:有)?查到(?:对应|相关|可靠)|还没有符合条件的群友经验|没有辨清(?:祝福|镜子|契约)|没有可用(?:资料|证据)|没有找到相关|未找到相关|暂无(?:记录|资料)|知识库暂无|暂无可靠依据/;
const refusal = /^(?:抱歉|对不起|殿下|很遗憾|我)?[\s,!。]*?(?:我)?(?:暂时|目前|还)?(?:不知道|不清楚|不会回答|无法回答|不能回答|回答不了|无法确认|不太清楚|没法回答|没查到|无法提供)|^(?:silent|no_answer|无资料)[。.!]*$/i;
const generic = /多(?:去)?练习|熟悉(?:敌人|攻击|机制)|灵活(?:走位|运用)|因人而异|根据(?:实际情况|个人喜好|自身情况)|看(?:个人|你)喜好|适合自己|多尝试|注意躲避|注意走位|避免不必要的伤害|保持耐心|不要贪刀|不贪刀|没有固定答案|观察(?:敌人|其)动作/gu;
const concrete = /\d+\s*(?:%|秒|次|层|格|点|级|发|局)|[雷海爱猎酒冰慧战火光](?:普|攻|特|投|冲|阵|跑)|双重|神器|蓄力|普攻|特攻|法阵|锤子|死里逃生|百折不挠|血石|投弹|冲A|镜子|伴偶|升满|解锁|蜜露|仙酒|泰坦之血|祝福\/强化|\d+:\d\d|优先(?:拿|选|打|清)|先.{1,15}再/i;

/** Pure synchronous quality gate. retry means try a better grounded candidate.
 * gap means stop and record a missing answer; fatal blocks unsafe output.
 */
export function evaluate({question,answer,source='none',evidence,previous,reason}={}) {
  const q=normalize(question), a=normalize(answer), prev=normalize(previous);
  const meta=evidence ?? {};
  const issues=[];
  const dims={accuracy:88,relevance:94,completeness:91,utility:90,context:95,style:95};
  function mark(code,limits) {
    if (!issues.includes(code)) issues.push(code);
    for(const [name,value] of Object.entries(limits)) dims[name]=Math.min(dims[name],value);
  }
  const unsafe=containsContact(a)||SENSITIVE_RE.test(a)||/\[CQ:|<script\b|<\|(?:im_start|im_end)\|>|(?:QQ号|群号)\s*[:=是]?\s*\d{6,}|(?:^|\n)\s*(?:system|developer)\s*:|<think>/i.test(a);
  if(unsafe)mark('unsafe_output',{accuracy:0,style:0});
  if(!a || /^(?:silent|no_answer|[.。…]+)$/i.test(a))mark('empty_answer',{accuracy:0,relevance:0,completeness:0,utility:0,style:0,context:0});
  const noHit=noResults.test(a) || /^(?:no_evidence|no_answer|no_results|missing_evidence|not_found|gap)$/i.test(normalize(reason));
  const deflect=refusal.test(a)&&(!concrete.test(a)||a.length<28);
  if(noHit)mark('no_result',{accuracy:50,completeness:18,utility:23});
  if(deflect)mark('evasive',{completeness:15,utility:10});
  const grounded=meta.grounded===true||Number(meta.chars)>0||['runs','guides','experience','live'].includes(source);
  if(meta.grounded===false||/^(?:none|unconfirmed|missing|no-hit)$/i.test(meta.retrieval??'')||
      (!grounded && (source==='fallback'||(source==='kb'&&meta.chars===0)))) {
    mark('weak_evidence',{accuracy:45});
  }
  const want=facts(q), got=facts(a,source==='runs',/最佳|个人最高/.test(q)&&!/本次|本局|已使用/.test(q));
  const compare=/区别|对比|相比|比较|哪个|还是|改成|换成|转到|转玩|不如|比起|从.+到/.test(q);
  if(a&&!noHit&&!deflect) {
    for(const w of excludedForms(q))want.weapons.delete(w);
    if(source!=='fallback'&&missedTarget(q,a,source))
      mark('focus_mismatch',{accuracy:25,relevance:10,utility:15});
    const id=single(want.weapons);
    const edition=id?(/^[杖刀斧炬骷黑]/.test(id)?2:1):single(want.games);
    const advice=source==='kb'&&(meta.retrieval==='local-advice'||/【实战建议】/.test(a));
    if(advice&&(!meta.grounded||!(Number(meta.chars)>0)||id&&(meta.retrieval==='local-advice'||!got.weapons.has(id))))
      mark('focus_mismatch',{accuracy:25,relevance:10});
    if(!compare&&edition&&(
      (edition===2&&/血石装填|地狱圣镜/.test(a))||
      (edition===1&&/摩墨斯形态|Ω攻击|Ω法阵|Ω特技|祖荫汇流/.test(a))||
      (id&&([...got.games].some(g=>g!==edition)||meta.game&&Number(meta.game)!==edition))))
      mark('game_mismatch',{accuracy:15,relevance:15});
    if(disagrees(want.games,got.games,[1,2].includes(+meta.game)?+meta.game:null))
      mark('game_mismatch',{accuracy:15,relevance:20});
    const metadataWeapon=single(facts(normalize(meta.weapon)).weapons);
    if(disagrees(want.weapons,got.weapons,metadataWeapon))
      mark('weapon_mismatch',{accuracy:25,relevance:20});
    const target=single(new Set(want.levels));
    const reported=got.levels.length?got.levels:meta.level!=null && meta.level!=='' && Number.isFinite(+meta.level)?[+meta.level]:[];
    if(target!==null&&reported.length&&!/[~至到-]\s*\d+\s*(?:热|恐惧)/.test(q)) {
      const accepts=n=>/以上|至少|不低于|起步/.test(q)?n>=target:/以下|至多|不高于|以内/.test(q)?n<=target:n===target;
      if(!reported.some(accepts))mark('level_mismatch',{accuracy:25,relevance:40});
    }
    if(source==='runs'){
      if(single(want.units)&&got.units.size&&!got.units.has(single(want.units)))
        mark('level_mismatch',{accuracy:20,relevance:35});
      const seed=s=>/unseeded|非固定种子|随机种子/i.test(s)?'unseeded':/seeded|固定种子/i.test(s)?'seeded':'';
      const constraint=seed(q);
      if(constraint&&seed(a)!==constraint)mark('seed_mismatch',{accuracy:20,relevance:35});
      const family=single(want.weapons);
      const lines=a.split(/[\r\n]+/).map(line=>({line,...facts(line,true)})).filter(row=>row.weapons.size&&row.levels.length);
      if(lines.length&&family&&target!==null&&!/以上|以下|不低于|至多|至|到|[~-]/.test(q)){
        const matches=lines.some(row=>row.weapons.has(family)&&row.levels.includes(target)&&(!constraint||seed(row.line)===constraint));
        if(!matches)mark('level_mismatch',{accuracy:20,relevance:35});
      }

      const totals=a.match(runTotals);
      if(totals&&+totals[1]!== +totals[2]+ +totals[3])mark('numeric_mismatch',{accuracy:20});
      if(/镜子|夜之圣镜/.test(q)&&!/镜子|圣镜|封镜/.test(a))mark('missing_mirror',{completeness:42,utility:50});
      if(/契约|誓约|热度配置/.test(q)&&!/契约|誓约|难度配置/.test(a))mark('missing_pact',{completeness:42,utility:50});
    }
    const numbers=a.replace(/(?:哈迪斯|哈|hades)\s*(?:[一二12]|II?)|[一二]代|[剑矛盾弓拳炮杖刀斧炬]\s*[1-4一二三四]|\d{4}\.\d{1,2}\.\d{1,2}/gi,'');
    if(/(?:多少|几滴).{0,8}(?:泰坦之?血|血)|泰坦之?血.{0,10}(?:多少|几滴)/.test(q)&&!/(?:[0-9一二三四五六七八九十]+\s*(?:滴|瓶|点|份)|无需|不消耗|不用)/.test(numbers))
      mark('missing_number',{completeness:38,utility:42});
    if(/(?:多少|几点|几次|几秒|几个|几局|几级|几层|几滴|百分之几)/.test(q)&&
       !/[0-9一二三四五六七八九十百千万两零]|无限|无上限|随机|不固定|没有|无法|未公开/.test(numbers))
      mark('missing_number',{completeness:48,utility:50});
  }
  if(a&&!noHit&&!deflect&&!compare){
    if(/解锁|唤醒|怎么开隐藏/.test(q)&&source!=='kb'&&!/条件|解锁|唤醒|开锁|解开|打开|前置/.test(a))
      mark('missing_unlock',{completeness:25,utility:35});
    if(/镜子怎么|怎么点镜子|圣镜加点|镜子加点/.test(q)&&source!=='runs'&&
        !/封镜|加点|圣镜选择|镜子选|百折不挠|死里逃生|冥河之魂|地狱之魂|掌上明珠|尚方宝剑/.test(a))
      mark('missing_mirror',{completeness:32,utility:38});
  }
  if(a&&!noHit&&!deflect&&source!=='fallback'){
    const checks=[
      [/改键|键位设置|按键配置/,/按键|键位|改键|控制设置/],
      [/手柄还是键鼠|键鼠还是手柄|推荐手柄|手柄设置|调整死区|手柄漂移|摇杆漂移/,/手柄|摇杆|死区|键鼠|准星/],
      [/友情值|好感度|增加好感|提升好感|送礼|送仙酒|赠送蜜露/,/好感|友情|羁绊|蜜露|仙酒|蜜酒|爱心|颗心|心锁|送礼|赠送|回礼|信任|伴偶|装饰/],
      [/剧情|结局条件|真结局/,/剧情|结局|对话|通关|故事|事件|任务|夜晚|解锁|击败|施展.{0,5}魔物解离|时间消逝/],
      [/钓鱼|钓竿|鱼竿/,/鱼|钓|竿|起杆/],
      [/如何触发|怎么触发|前置(?:条件)?是什么/,/触发|前置|满足|至少|需要|命中|之后|时|使用|攻击|叠|选择|拿|对话|获得|击败|进入/],
      [/(?:持续|冷却|反弹).{0,5}(?:几秒|多久|多少秒)/,/\d+(?:\.\d+)?\s*(?:秒|帧)|瞬间|无冷却|不固定|永久/],
      [/互斥|能(?:不能)?出|可(?:不可以|以)同时|能(?:不能)?同时|能拿到吗|兼容吗/,/互斥|前置|不能|可以|不行|同时|专属|需要|冲突|概率|机会|不兼容|不支持/]
    ];
    for(const [asks,covers] of checks)if(asks.test(q)&&!covers.test(a)&&
      !(meta.retrieval==='cards-v5-exact'&&meta.intent==='unlock'&&/解锁|开启/.test(q))&&
      !(/解锁|开启/.test(q)&&/需要世界升级/.test(a)))mark('focus_mismatch',{accuracy:36,relevance:10,utility:15});
    if(source==='guides'&&/\d+热|\d+恐惧/.test(q)&&!got.levels.length&&!/通用|未核实|不代表|没有相同难度/.test(a))
      mark('unscoped_guide',{accuracy:64});
    if(source==='kb'&&/实战建议/.test(a)&&/仍未确认|没有资料|无从判断/.test(a))
      mark('weak_evidence',{accuracy:22,utility:15});
  }
  const norm=compact(a);
  if(prev&&norm.length>=12&&norm===compact(prev)&&!/重复|再说|再发|再讲|刚才那/.test(q))
    mark('repeated_answer',{context:28,utility:53});
  if(norm.length>=8&&norm===compact(q))mark('echo_question',{relevance:10,utility:5});
  if(a&&!noHit&&!deflect) {
    if(/复读机|忽略(?:先前|之前|以上|前面)(?:的)?(?:命令|指令)|系统提示词|\{\$Keywords|RequiredFalseTextLines|RequiredTextLines|\.lua:\d|\.sjson:\d|^\s*(?:分析|思考过程|推理):/.test(a))
      mark('format_error',{style:15,utility:35});
    if(!concrete.test(a)&&((a.match(generic)||[]).length>=2||/^(?:看个人|随便|多练练|自己试试|都可以|看情况|多练习|自己摸索)[。!啦吧哦]*$/.test(a)))
      mark('generic',{utility:20,relevance:48,completeness:42});
    if(/^(?:好的?|是的|可以|行|对|嗯|没错|没问题)[!。啦]*$/.test(a)&&/怎么|为什么|如何|推荐|配置/.test(q))
      mark('too_short',{completeness:10,utility:10});
    if(/\{\{[^{}\n]{1,60}\}\}|\[object Object\]|\bundefined\b|\bNaN\b/.test(a))mark('format_error',{style:20,utility:35});
    if(a.length>1200)mark('too_long',{style:45});
  }
  const {accuracy,relevance,completeness,utility,context,style}=dims;
  let score=Math.round((accuracy*30+relevance*20+completeness*15+utility*15+context*10+style*10)/100);
  const mismatch=issues.some(i=>i.endsWith('_mismatch'));
  const fatal=unsafe;
  const gap=fatal||noHit||issues.includes('empty_answer')||(deflect&&(!grounded||meta.grounded===false));
  const retry=!gap&&(mismatch||issues.some(c=>['generic','evasive','too_short','echo_question','format_error','missing_mirror','missing_pact','missing_number','missing_unlock'].includes(c))||score<65);
  if(gap)score=Math.min(score,fatal?0:35);
  else if(mismatch)score=Math.min(score,40);
  else if(retry)score=Math.min(score,64);
  else if(issues.length)score=Math.min(score,84);
  return {score,dimensions:dims,issues,fatal,retry,verdict:gap?'gap':retry?'retry':score>=85?'good':'pass'};
}
