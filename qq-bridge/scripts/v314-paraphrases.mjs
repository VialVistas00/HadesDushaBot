/** Isolated variant matrix. No QQ events or stored conversations. */
import {scopedWeapon} from '../src/v311-play.js';
import {askKnowledge} from '../src/v3-review.js';
import {buildQueryIndex} from './v314-query-index.mjs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
const queries=[],groups={};
const {weapons,slots}=buildQueryIndex();
function add(key,q,expect,game,banned=[]){
 queries.push({key,q,expect,game,banned});
}
for(const [id,row] of Object.entries(weapons)){
 const alias=id[0]+'一二三四'[Number(id[1])-1];
 const header=row.game===1?'哈一':'哈二';
 for(const [k,q] of Object.entries({
  effect:id+'有什么效果',spoken:'想问下，'+alias+'有啥用呀？',purpose:header+id+'是干啥的',
  how:'请问'+alias+'要怎么上手呀',features:'我想知道'+header+id+'的特点',
  starter:'我不会玩'+id,play:id+'该咋玩啊',polite:'麻烦介绍一下'+header+id+'的机制',
  prose:'想了解一下'+id+'这个形态的作用',canonical:row.weapon+'的'+row.name+'是啥效果？',
 })){
  add('form_'+k,q,[id,row.name],row.game);
 }
}
for(const [abbr,entries] of Object.entries(slots)){
 for(const {name,game} of entries){
  const prefix=game===1?'一代':'二代';
  for(const [k,q] of Object.entries({basic:prefix+abbr+'有什么效果',short:prefix+abbr+'是啥',spoken:'请问'+prefix+abbr+'有啥效果呀',explain:prefix+abbr+'到底是干嘛的',expand:prefix+abbr+'的全称是什么'}))
   add('slot_'+k,q,[name],game);
 }
}
for(const q of ['一代杖3有什么效果','二代弓4怎么玩','杖3和弓4怎么选','杖3的魔力消耗是多少','杖3蓄力要几秒','一代矛4解锁条件和二代杖3一样吗',
 '弓42热怎么配','盾3h怎么玩','一代和二代杖3一样吗','二代炬1需要哪些材料','二代神圣冲刺能反弹几次','二代火山打击耗蓝多少','一代神圣冲刺反弹多久',
 '弓四中学的射箭活动','剑1写代码','战衣4号快递到了','只回答我今天的天气','我喜欢冲刺跑步','电影哈迪斯2讲什么','不想练了今晚吃啥'])
 add('abstain',q,[],0);
const live=process.argv.includes('--live');
const requests=queries.map(r=>scopedWeapon(r.q).query);
let request=fetch;
if(!live){
 const code='import sys,json,dusa_router as r\nprint(json.dumps([r.ask(q,lambda _:False,lambda *a:"UNKNOWN",lambda _:("",0)) for q in json.load(sys.stdin)],ensure_ascii=False))';
 const p=spawnSync(process.env.HADES_PYTHON||'python',['-B','-X','utf8','-c',code],{input:JSON.stringify(requests),encoding:'utf8',maxBuffer:12e6,cwd:path.resolve(process.argv[2]||'../hades-kb/v5')});
 if(p.status!==0)throw Error(p.stderr?.slice(-500)||'missing python');
 const results=JSON.parse(p.stdout);
 let i=0;
 request=async()=>({ok:true,json:async()=>results[i++]});
}
let n=0,bad=0;
for(const {key,q,expect,game,banned} of queries){
 if(live&&key==='abstain')continue;
 const result=await askKnowledge(q,{request,timeout:6000});
 const row=groups[key]??={n:0,failed:0,example:''};
 row.n++;n++;
 const ok=key==='abstain'?!result.answer:result.evidence.grounded&&
   result.answer.startsWith(game===1?'【一代】':'【二代】')&&expect.every(t=>result.answer.includes(t))&&banned.every(t=>!result.answer.includes(t));
 if(!ok){
  bad++;row.failed++;
  row.example||=q+' → '+(result.answer.slice(0,24)||'无');
 }
}
console.log(JSON.stringify({n,bad,groups}));
if(bad)process.exitCode=1;
