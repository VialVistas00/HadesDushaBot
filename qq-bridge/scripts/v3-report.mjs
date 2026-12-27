/**
 * Read-only audit of a V3 snapshot. Never instantiate createLedger (its startup
 * tick can publish policies and write reports). No network or message APIs.
 * node scripts/v3-report.mjs [--state DIR_OR_STATE_JSON] [--out report.md]
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {DAY,keyOf,ROUTES} from '../src/v3-ledger.js';
import {parseIntent} from '../src/v3-intent.js';

const script=fileURLToPath(import.meta.url);
const defaultState=path.resolve(path.dirname(script),'../state');
const sources=new Set([...ROUTES,'kb','live']);
const routes={runs:'通关记录',guides:'攻略',experience:'群友经验'};
const intents={build:'配装',strategy:'打法',run:'战绩',guide:'资料'};
const facets={mirror:'圣镜',hammer:'锤子',panel:'面板',pact:'契约或誓约',weapon:'武器',topic:'主题'};
const fixes={
  '安全拦截':'复核被拦截的来源和清洗规则，保留发送前安全检查。',
  '发送失败':'检查桥接连接与发送回执，先排除投递问题。',
  '服务故障':'检查检索服务、超时和错误日志，恢复后重放同类问题。',
  '条件错配':'对照游戏代数、武器形态和难度检查检索过滤条件。',
  '缺少知识':'核对游戏资料，补充能直接回答问题的证据。',
  '高置信纠错':'核查被引用的回答和证据，确认后加入回归用例。',
  '模型复核提示':'抽查回答是否满足问题焦点。独立模型只提供线索，不据此断定事实。',
  '低分回答':'抽查检索结果，补足具体步骤或数值。'
};
const issues=t=>Array.isArray(t.issues)?t.issues:[];
const isSent=t=>t.status==='sent';
const hasFault=t=>Boolean(t.error);
const blocked=t=>t.status==='blocked';
const mismatch=t=>issues(t).some(i=>['game_mismatch','weapon_mismatch','level_mismatch','numeric_mismatch'].includes(i));
const high=t=>isSent(t)&&t.negative===true&&t.confidence==='high'&&
  !['follow_up','rephrase','clarify'].includes(t.feedbackReason);
const missing=t=>isSent(t)&&!hasFault(t)&&!mismatch(t)&&!issues(t).includes('unsafe_output')&&
  (t.source==='fallback'||issues(t).includes('no_result'));
const answered=t=>isSent(t)&&sources.has(t.source)&&!hasFault(t)&&!mismatch(t)&&!missing(t)&&!issues(t).includes('unsafe_output');
const low=t=>answered(t)&&Number.isFinite(t.score)&&t.score<75;
const improved=t=>answered(t)&&t.improved===true;
const flagged=t=>isSent(t)&&t.source!=='fallback'&&['off_topic','generic','abstain'].includes(t.assessment);
const candidate=t=>answered(t)&&!flagged(t)&&t.score>=90&&t.score<=100&&Number.isFinite(t.score)&&
  t.positive===true&&!t.negative&&!t.clarify&&Array.isArray(t.issues)&&!t.issues.length;

// Only output keywords reconstructed by the fixed-vocabulary parser, even if a
// private file was edited. Never interpolate the raw topic, key, issue or ID.
function keywords(t) {
  if(typeof t.topic!=='string'||t.topic.length>100)return '';
  const {normalized}=parseIntent(t.topic);
  if(!normalized||!/^[一-龥0-9a-z ]+$/u.test(normalized)||/\d{4}/.test(normalized))return '';
  return normalized;
}
function classify(t){
  if(blocked(t))return '安全拦截';
  if(t.status==='failed')return '发送失败';
  if(hasFault(t))return '服务故障';
  if(!isSent(t))return '';
  if(high(t))return '高置信纠错';
  if(mismatch(t))return '条件错配';
  if(missing(t))return '缺少知识';
  if(flagged(t))return '模型复核提示';
  return low(t)?'低分回答':'';
}
const count=(rows,fn)=>rows.filter(fn).length;
function ratio(rows) {
  const total=count(rows,answered),wins=count(rows,improved);
  return total?((100*wins/total).toFixed(1)+'%（'+wins+'/'+total+'）'):'样本不足';
}

function policies(state,now){
  let invalid=0;
  const entries=[];
  for(const [key,rule] of Object.entries(state.rules||{})){
    const m=/^([012])\.(build|strategy|guide|run)\.(general|level)\.(mirror|hammer|panel|pact|weapon|topic)$/.exec(key);
    const change=state.history?.findLast(c=>c?.key===key);
    if(!m||!ROUTES.includes(rule?.route)||!Number.isFinite(rule.expires)||rule.expires<=now||
       !Number.isFinite(rule.at)||rule.at>now||!change||change.why!=='passed_replay'||
       change.route!==rule.route||change.version!==rule.version||!change.test?.pass||
       change.test.route!==rule.route||rule.at!==change.at||rule.expires>change.at+14*DAY){invalid++;continue}
    const game=['代数未指定','一代','二代'][+m[1]];
    entries.push('- '+[game,intents[m[2]],m[3]==='level'?'指定难度':'一般',facets[m[4]]].join(' · ')+' → '+routes[rule.route]);
  }
  const cool=Object.values(state.cooldown||{}).filter(v=>Number.isFinite(v)&&v>now).length;
  return ['## 策略状态','',
    '账本中有 '+entries.length+' 条有效期内且有回放记录的偏好，'+cool+' 项冷却中，'+invalid+' 条已过期或无法核对。实际应用仍需通过运行时检查。',
    ...entries];
}

export function renderReport(state,now=Date.now()){
  if(state.schema!==3||!Array.isArray(state.turns))throw Error('invalid review schema');
  const seen=new Set();
  const week=state.turns.filter(t=>{
    if(!t||!Number.isFinite(t.at)||t.at<now-7*DAY||t.at>now)return false;
    if(t.id!=null&&seen.has(t.id))return false;
    if(t.id!=null)seen.add(t.id);
    return true;
  });
  const day=week.filter(t=>t.at>=now-DAY);
  const stamp=new Date(now+8*3600000).toISOString().slice(0,16).replace('T',' ');
  const lines=['# 杜莎 V3 错题巡检','','截至北京时间 '+stamp+'。按最近 24 小时和 168 小时滚动统计。',''];
  if(!week.length)lines.push('近 7 天样本不足，无法评价回答质量。','');
  const metrics=[
    ['记录总数',()=>true],['实际发送',isSent],['发送失败',t=>t.status==='failed'],
    ['安全拦截',blocked],['取消或抑制',t=>['cancelled','suppressed'].includes(t.status)],
    ['服务故障',hasFault],['缺少知识',missing],['条件错配',t=>isSent(t)&&mismatch(t)],
    ['高置信纠错',high],['追问或澄清',t=>isSent(t)&&t.clarify===true],
    ['独立模型已复核',t=>isSent(t)&&!!t.assessment&&t.assessment!=='skipped'],['模型提示待检查',flagged],
    ['低分回答（低于 75 分）',low],['改进回答',improved],['可复核候选',candidate]
  ];
  lines.push('| 指标 | 近 1 天 | 近 7 天 |','|---|---:|---:|',
    ...metrics.map(([name,fn])=>'| '+name+' | '+count(day,fn)+' | '+count(week,fn)+' |'),
    '| 改进率 | '+ratio(day)+' | '+ratio(week)+' |','',
    '独立模型只评价回答可用性，不能验证游戏事实。实际发送包含兜底提示。故障与投递状态可能重叠。缺少知识按无服务错误、无条件错配的已发送兜底或未命中计。高置信纠错指引用关联的负面反馈，不代表错误已经核实。','',
    '改进率以已发送且无故障、无错配、无安全问题的有效非兜底回答为分母，以其中账本标记为改进的回答为分子。改进标记表示首选答案未通过或替代答案提高至少 10 分，不是准确率。','',
    '## 近 7 天重复错题与建议','');
  const clusters=new Map(),steps=new Set(),topics=new Set();
  for(const t of week){
    const label=classify(t);
    if(!label&&!candidate(t))continue;
    const topic=keywords(t);
    if(topic&&candidate(t))topics.add(topic);
    if(!label)continue;
    steps.add(label);
    if(!topic)continue;
    const id=topic+'|'+label;
    const row=clusters.get(id)||{label,topic,n:0};
    row.n++;clusters.set(id,row);
  }
  const repeats=[...clusters.values()].filter(c=>c.n>=2).sort((a,b)=>b.n-a.n).slice(0,15);
  if(!repeats.length)lines.push('未发现可归类的重复问题，单次记录不足以判断趋势。');
  for(const c of repeats)lines.push('- '+c.topic+' · '+c.label+'，共 '+c.n+' 次。');
  if(steps.size)lines.push('','### 下一步','');
  for(const label of steps)lines.push('- '+fixes[label]);
  const sourcesMap={kb:'本地知识',guides:'群攻略',runs:'通关样本',experience:'历史经验',live:'近期讨论',fallback:'兜底或追问'};
  lines.push('','## 各来源表现','', '| 来源 | 送达 | 模型提示 | 引用负评 | 替代首答 |','|---|---:|---:|---:|---:|');
  for(const [id,name] of Object.entries(sourcesMap)){
    const samples=week.filter(t=>isSent(t)&&t.source===id);
    lines.push('| '+[name,samples.length,count(samples,flagged),count(samples,high),count(samples,improved)].join(' | ')+' |');
  }
  const previous=state.turns.filter(t=>Number.isFinite(t.at)&&t.at<now-7*DAY&&t.at>=now-14*DAY);
  const trend=(rows)=>{
    const sent=count(rows,isSent);
    if(sent<20)return null;
    const n=count(rows,t=>missing(t)||high(t)||low(t)||mismatch(t)&&isSent(t));
    return {n,sent,share:n/sent};
  };
  const last=trend(previous),current=trend(week);
  lines.push('','## 两周对照','');
  if(last&&current){
    const delta=(current.share-last.share)*100;
    lines.push('待复查比例从前七天的 '+last.n+'/'+last.sent+' 变为近七天的 '+current.n+'/'+current.sent+'，相差 '+delta.toFixed(1)+' 个百分点。');
    lines.push('分子按回答去重，含知识缺口、引用负评、低分和错配。样本构成可能改变，不能单凭比例变化断定策略效果。');
  } else lines.push('两段时间各至少需要 20 条送达记录。当前样本不足，不下趋势结论。');
  lines.push('','## 候选训练关键词','',
    '仅列已发送、至少 90 分、有正反馈且无负反馈、澄清、故障和问题标记的安全关键词。需人工复核后再使用。','');
  if(!topics.size)lines.push('安全候选样本不足。');
  for(const topic of [...topics].slice(0,50))lines.push('- '+topic);
  lines.push('',...policies(state,now),'');
  if(Number.isSafeInteger(state.canary?.passed)&&Number.isSafeInteger(state.canary?.cases))
    lines.push('最近一次回归通过 '+state.canary.passed+'/'+state.canary.cases+' 题。');
  if(Number.isSafeInteger(state.recheck?.checked)&&Number.isSafeInteger(state.recheck?.withCandidate)){
    lines.push('','## 错题复查','',
      '重新检索了 '+state.recheck.checked+' 个匿名主题，发现 '+state.recheck.withCandidate+' 个候选。未自动更改旧答复或向群里发送。');
    for(const item of (Array.isArray(state.recheck.items)?state.recheck.items:[]).slice(0,40)){
      const topic=keywords(item||{});
      const valid=(Array.isArray(item?.hits)?item.hits:[]).map(h=>sourcesMap[h?.source]).filter(v=>typeof v==='string');
      if(topic&&valid.length)lines.push('- '+topic+' · 待确认来源 '+valid.join('、'));
    }
  }
  lines.push('');
  return lines.join('\n');
}

function load(input){
  const resolved=path.resolve(input);
  let file;
  if(path.basename(resolved)==='state.json')file=resolved;
  else if(/^review-[a-f0-9]{16}$/.test(path.basename(resolved)))file=path.join(resolved,'state.json');
  else {
    const group=JSON.parse(fs.readFileSync(path.join(resolved,'hades-group.json'),'utf8').replace(/^\uFEFF/,''));
    if(!/^\d+$/.test(String(group)))throw Error('invalid group');
    file=path.join(resolved,'review-'+keyOf(String(group)),'state.json');
  }
  const data=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
  const extra=name=>{
    try{return JSON.parse(fs.readFileSync(path.join(path.dirname(file),name+'.json'),'utf8'))}
    catch{return null}
  };
  return {...data,canary:extra('canary'),recheck:extra('recheck')};
}

function main(argv){
  const args=new Map();
  for(let i=0;i<argv.length;i+=2){
    const flag=argv[i],value=argv[i+1];
    if(!['--state','--out'].includes(flag)||!value||value.startsWith('--')||args.has(flag))throw Error('invalid flags');
    args.set(flag,value);
  }
  let state;
  try{state=load(args.get('--state')||defaultState)}catch(e){
    if(e.code!=='ENOENT')throw e;
    state={schema:3,turns:[]};
  }
  const report=renderReport(state),out=args.get('--out');
  if(!out){process.stdout.write(report);return}
  if(!/^(?:v3-)?report(?:-\d{4}-\d{2}-\d{2})?\.md$/i.test(path.basename(out)))throw Error('invalid report target');
  fs.writeFileSync(out,report,{flag:'wx',mode:0o600});
}
if(process.argv[1]&&path.resolve(process.argv[1])===script){
  try{main(process.argv.slice(2))}catch{
    process.stderr.write('巡检失败。请检查账本、参数及输出位置。仅可新建 report.md 或 v3-report.md，可加 -YYYY-MM-DD 后缀。\n');
    process.exitCode=1;
  }
}
