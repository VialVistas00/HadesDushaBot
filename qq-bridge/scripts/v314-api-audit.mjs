/** Replays the actual Node request/response adapter. No QQ runtime, no chat
 * database, no user IDs. Default runs a fixture process, --live uses only
 * the loopback API the bridge already calls. */
import assert from 'node:assert/strict';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {askKnowledge} from '../src/v3-review.js';
import {aspects1} from '../src/v3-aspects1.js';
import {aspects2} from '../src/v3-aspects2.js';
import {buildQueryIndex} from './v314-query-index.mjs';
import {scopedWeapon} from '../src/v311-play.js';

const live=process.argv.includes('--live'),queries=[];
for(const [id,row] of Object.entries({...aspects1,...aspects2})){
 for(const q of [id+'有什么效果',row.weapon+'·'+row.name+'有什么效果'])
  queries.push({q,required:[id,row.name,row.mechanic],game:aspects1[id]?1:2});
}
for(const [short,entries] of Object.entries(buildQueryIndex().slots)){
 for(const {game,name} of entries)queries.push({q:'哈'+game+short+'有什么效果',required:[name],game});
}
const hard=[
 ['杖3怎么玩（详细点）','杖3','摩墨斯','Ω'],
 ['炬1的技能干嘛的','炬1','墨利诺厄'],
 ['盾三雷特怎么玩','盾3','雷霆乱舞','飞盾'],
 ['弓四怎么解锁','5 滴'],
 ['矛4怎么解锁','阿喀琉斯'],
 ['炮4怎么解锁','路西法']
];
const unsupported=['一代战冲的数值','杖3蓄力几秒','杖3需要哪些材料','二代火山打击消耗多少魔力','二代神圣冲刺冷却多久','二代神圣冲刺最多反弹几次','二代神圣冲刺升一级伤害多少','一代神圣冲刺反弹几秒'];
if(!live||process.argv.includes('--extended')){
 for(const [q,...required] of hard)queries.push({q,required});
 for(const q of unsupported)queries.push({q,unsupported:true});
}
const queued=queries.map(({q})=>scopedWeapon(q).query);
const run=String.raw`
import sys,json
import dusa_router
def stub(*args):return '建议|杖3形态|神圣冲刺' if args[0]==dusa_router.fallback.REWRITE else 'UNKNOWN'
print(json.dumps([dusa_router.ask(q,lambda _:True,stub,lambda _:('',0)) for q in json.load(sys.stdin)],ensure_ascii=False))
`;
let request=fetch;
if(!live){
 const res=spawnSync(process.env.HADES_PYTHON||'python',['-B','-X','utf8','-c',run],{
  cwd:path.resolve(process.argv[2]||'../hades-kb/v5'),input:JSON.stringify(queued),maxBuffer:8e6,encoding:'utf8'});
 if(res.status!==0)throw Error('Fixture process failed: '+String(res.stderr||res.error).slice(-450));
 const data=JSON.parse(res.stdout);
 let i=0;
 request=async(_,init)=>{
  assert.equal(JSON.parse(init.body).question,queued[i]);
  const payload=data[i++];
  return {ok:true,json:async()=>payload};
 };
}
let failed=0;
for(const {q,required,unsupported,game} of queries){
 const result=await askKnowledge(q,{request,timeout:30000});
 if(unsupported?!!result.answer:!result.evidence.grounded||required.some(t=>!result.answer.includes(t.normalize('NFKC')))||
    game&&!result.answer.startsWith(game===2?'【二代】':'【一代】')){
  console.log('Failed',q,result.evidence.retrieval,result.answer.slice(0,45));failed++;
 }
}
console.log(JSON.stringify({mode:live?'loopback':'fixture',total:queries.length,failed}));
if(failed)process.exitCode=1;
