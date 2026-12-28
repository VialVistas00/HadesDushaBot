/**
 * Read-only Hades run audit. Queries and dimensions are fixed independent of
 * private records. The oracle filters the loaded rows without queryRuns,
 * normalizeDifficulty, parseIntent, or consulting the retrieved response.
 *
 * node scripts/v3-runs-audit.mjs <state directory>
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {regressionBrain} from './v3-regression.mjs';
import {createReviewer} from '../src/v3-review.js';
import {loadRuns} from '../src/hades-runs.js';

const forms=[...'剑盾拳炮弓矛'].flatMap(f=>[1,2,3,4].map(i=>f+i));
function* questions(){
  for(const weapon of forms){
    const scope={game:1,weapon};
    yield ['weapon',weapon+'通关截图',scope];
    yield ['stats',weapon+'通关战绩统计',{...scope,stats:true}];
    yield ['speed',weapon+'最快通关记录',{...scope,speed:true}];
    yield ['highest',weapon+'最高热度截图',{...scope,maximum:true}];
    yield ['hall',weapon+'名人堂通关截图',{...scope,hall:true}];
    for(const seed of ['seeded','unseeded']){
      const spec={...scope,seed,hall:true};
      yield ['seed','名人堂 '+weapon+' '+seed+' 通关截图',spec];
      yield ['seed-stats','名人堂 '+weapon+' '+seed+' 几局',{...spec,stats:true}];
      yield ['seed-speed','名人堂 '+weapon+' '+seed+' 最快通关记录',{...spec,speed:true}];
    }
    for(const level of [0,32,45,50,55,60,64,99])
      yield ['heat',weapon+' '+level+'热通关截图',{...scope,level}];
    for(const [mod,more] of [['以上',{min:50}],['以下',{max:50}]])
      yield ['bound',weapon+' 50热'+mod+'的战绩',{...scope,...more}];
    yield ['range',weapon+' 50到55热通关截图',{...scope,min:50,max:55}];
    yield ['range',weapon+' 50热至55热通关统计截图',{...scope,min:50,max:55,stats:true}];
    yield ['range-speed',weapon+' 50至55热最快通关截图',{...scope,min:50,max:55,speed:true}];
    for(const [field,name] of [['mirror','镜子'],['pact','契约'],['boons','祝福']])
      for(const level of [50,60,64])
        yield ['detail-'+field,weapon+' '+level+'热通关截图的'+name,{...scope,level,field}];
    yield ['hanzi',weapon+' 五十热通关记录',{...scope,level:50}];
    yield ['hanzi',weapon+' 六十四热通关截图',{...scope,level:64}];
    yield ['compact',weapon+'50热通关截图',{...scope,level:50}];
    yield ['reverse',weapon+' 热度为50 通关记录',{...scope,level:50}];
    yield ['best',weapon+' 最高热度战绩',{...scope,maximum:true}];
  }
  for(const [name,weapon] of [['喀戎','弓2'],['罗摩','弓4'],['赫拉弓','弓3'],['宙斯盾','盾3'],['贝奥武夫','盾4'],['关刀','矛4'],['亚瑟剑','剑4'],['路西法炮','炮4']]){
    yield ['aspect-name','名人堂 '+name+' 最快截图',{game:1,weapon,hall:true,speed:true}];
    yield ['aspect-name',name+' 50热通关截图',{game:1,weapon,level:50}];
  }
  for(const [name,weapon] of [['盾三','盾3'],['盾四','盾4'],['弓二','弓2'],['炮二','炮2']]){
    for(const [word,seed] of [['固定种子','seeded'],['非固定种子','unseeded'],['随机种子','unseeded']]){
      const spec={game:1,weapon,hall:true,seed};
      yield ['seed-cn','名人堂'+name+word+'通关截图',spec];
      yield ['seed-upper','名人堂'+name+'55热以下'+word+'最快通关截图',{...spec,max:55,speed:true}];
      yield ['seed-range','名人堂'+name+'50到60热'+word+'战绩统计',{...spec,min:50,max:60,stats:true}];
    }
    yield ['detail-both',name+' 50热截图里的镜子和契约',{game:1,weapon,level:50,field:'both'}];
    yield ['detail-both',name+' 60热截图里的镜子和契约',{game:1,weapon,level:60,field:'both'}];
    yield ['bound-stats',name+'至少50热的战绩分布',{game:1,weapon,min:50,stats:true}];
    yield ['bound-stats',name+'至多50热的战绩分布',{game:1,weapon,max:50,stats:true}];
  }
  for(const family of '剑盾拳炮弓矛'){
    yield ['family',family+' 32热通关记录',{game:1,family,level:32}];
    yield ['family','哈一 '+family+'战绩统计',{game:1,family,stats:true}];
  }
  for(const [name,family] of [['双刀','刀'],['法杖','杖'],['黑甲','黑'],['火炬','炬']])
    for(const level of [2,8,18,24,32])
      yield ['family2','哈二 '+name+' '+level+'恐惧通关截图',{game:2,family,name,level}];
  for(const level of [0,1,2,3,8,10,16,17,18,20,24,32,64]){
    const spec={game:2,level};
    yield ['fear','哈二 '+level+'恐惧通关截图',spec];
    yield ['fear-pact','哈二 '+level+'恐惧通关截图的誓约',{...spec,field:'pact'}];
    yield ['fear-reverse','哈二 恐惧'+level+' 通关战绩',spec];
  }
  for(const game of [1,2]){
    yield ['game-stats','哈'+game+' 战绩统计',{game,stats:true}];
    yield ['game-speed','哈'+game+' 最快通关截图',{game,speed:true}];
  }
  for(const [q,spec] of [
    ['哈二盾三64热通关截图',{game:2,weapon:'盾3',level:64}],
    ['哈一双刀32恐惧通关截图',{game:1,unit:'恐惧'}],
    ['哈二32热通关截图',{game:2,unit:'热'}],
    ['哈一32恐惧通关截图',{game:1,unit:'恐惧'}],
    ['哈二盾三名人堂截图',{game:2,weapon:'盾3',hall:true}]
  ])yield ['cross',q,spec];
}
function duration(t){
  const [m,s]=t.split(':');
  return Number(m)*60+Number(s);
}
function select(rows,c){
  if(c.unit&&c.unit!==(c.game===1?'热':'恐惧'))return [];
  return rows.filter(r=>r.game===c.game&&(!c.weapon||c.weapon===r.weapon)&&
    (!c.family||r.weapon.startsWith(c.family)||r.aspect===(c.name||c.family))&&
    (!c.hall||r.hall)&&(!c.seed||r.seed===c.seed)&&(!c.speed||r.time)&&
    (!c.maximum||r.level!==null)&&(c.level===undefined||r.level===c.level)&&
    (c.min===undefined||r.level!==null&&r.level>=c.min)&&(c.max===undefined||r.level!==null&&r.level<=c.max));
}
const difficulty=r=>r.level===null?'未辨清':r.level+(r.game===1?'热':'恐惧');
function examine(rows,c,source,body){
  const matched=select(rows,c);
  const required=c.field==='both'?['mirror','pact']:c.field?[c.field]:[];
  const full=r=>required.every(k=>r[k]||k==='boons'&&r.iconBoons);
  const expected=c.field&&c.field!=='boons'?matched.filter(full):matched;
  const unknown=matched.length>0&&c.field&&!matched.some(full);
  const requestedHit=body.match(/匹配\s*(\d+)\s*局/);
  if(!matched.length||unknown){
    if(requestedHit&&Number(requestedHit[1])>0||/\d+:\d\d\.\d\d/.test(body))return 'false-positive';
    if(!body||source!=='fallback')return 'no-clarification';
    if(unknown&&!/辨清|未显示|没显示|看不清|未辨|未记录|不详|不足|缺少/.test(body))return 'missing-fields-not-explained';
    return '';
  }
  if(source!=='runs'||!requestedHit)return 'missed';
  if(Number(requestedHit[1])!==expected.length)return 'count';
  if(c.stats){
    const tally=new Map();
    for(const r of expected){
      const key=c.weapon?difficulty(r):r.weapon||r.aspect||'武器未辨清';
      tally.set(key,(tally.get(key)||0)+1);
    }
    const parts=body.split('\n')[1]?.split('、')||[];
    if(!parts.length||parts.length!==Math.min(25,tally.size))return 'histogram-size';
    for(const part of parts){
      const m=part.match(/^(.+?)\s+(\d+)局$/);
      if(!m||tally.get(m[1])!==Number(m[2]))return 'histogram';
      tally.delete(m[1]);
    }
    return '';
  }
  const details=body.split('\n').slice(1);
  let titles=0;
  for(let i=0;i<details.length;i++){
    const line=details[i];
    if(!/(?:^| · )哈[12] · /.test(line))continue;
    const tokens=line.split(' · ');
    const matching=expected.filter(r=>tokens.includes('哈'+r.game)&&
      (!r.weapon||tokens.includes(r.weapon))&&(!r.aspect||tokens.includes(r.aspect))&&
      tokens.includes(r.level===null?'难度未辨清':difficulty(r))&&(!r.time||tokens.includes(r.time))&&
      (!r.seed||tokens.includes(r.seed))&&(!r.hall||tokens.includes('名人堂')));
    if(!matching.length)return 'mixed-run';
    if(!titles&&c.speed&&matching.every(r=>duration(r.time)!==Math.min(...expected.map(x=>duration(x.time)))))return 'not-fastest';
    if(!titles&&c.maximum&&matching.every(r=>r.level!==Math.max(...expected.map(x=>x.level))))return 'not-maximum';
    const fields=[];
    for(let j=i+1;j<details.length;j++){
      const m=details[j].match(/^(祝福\/强化|补充图标|镜子|难度配置)[^：]*：(.+)$/);
      if(!m)break;
      fields.push([{'祝福/强化':'boons','补充图标':'iconBoons','镜子':'mirror','难度配置':'pact'}[m[1]],m[2]]);
    }
    if(!matching.some(r=>fields.every(([name,value])=>r[name]===value)))return 'mixed-fields';
    if(!titles&&required.some(key=>!fields.some(([name])=>name===key||key==='boons'&&name==='iconBoons')))return 'omitted-field';
    titles++;
  }
  return titles?'':'no-run-line';
}
export async function auditRuns(state){
  const group=String(JSON.parse(fs.readFileSync(path.join(state,'hades-group.json'),'utf8').replace(/^\uFEFF/,'')));
  if(!/^\d+$/.test(group))throw Error('bad state');
  const rows=loadRuns(path.join(state,'brain-v2'),group);
  if(!rows.length)throw Error('missing fixture');
  const {learner,close}=regressionBrain(state);
  const groups={},examples=[],reasons={};
  let total=0,failed=0;
  const reviewer=createReviewer({group:'42',lookup:learner.lookup,ledger:{preference:()=>null,record(){},feedback(){}},
    ask:async()=>({related:false,answer:'',evidence:{grounded:false}})});
  try{
    for(const [family,q,c] of questions()){
      const n=++total;
      const event={group_id:42,user_id:100+n,self_id:1,message_id:n,message_type:'group',
        message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
      const initial=await learner(event);
      let body='';
      const entry=await reviewer.reply({event,question:q,initial,send:async text=>{body=text;return {ok:true}}});
      const reason=examine(rows,c,entry?.source,body);
      const stats=groups[family]??={cases:0,failed:0};stats.cases++;
      if(!reason)continue;
      failed++;stats.failed++;
      reasons[reason]=(reasons[reason]||0)+1;
      if(examples.filter(e=>e.family===family&&e.reason===reason).length<5)examples.push({family,q,reason});
    }
  }finally{close()}
  return {total,passed:total-failed,failed,groups,reasons,examples};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{
    if(!process.argv[2])throw Error('missing state directory');
    const report=await auditRuns(path.resolve(process.argv[2]));
    console.log(JSON.stringify(report,null,2));
    if(report.failed)process.exitCode=1;
  }catch{
    console.error('离线巡检失败。请核对测试目录和代码依赖。');process.exitCode=2;
  }
}
