/** Deterministic coverage audit, not a blind accuracy test. Generated questions
 * must route to the correct version and preserve the approved card's wording. */
import fs from 'node:fs';
import path from 'node:path';
import {createReviewer} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';
const dir=path.resolve(process.argv[2]||'../hades-kb/v5');
const cards=JSON.parse(fs.readFileSync(path.join(dir,'cards.json'),'utf8'));
const proof=loadEvidence(dir),stats={},failures=[];
const patterns={effect:'有什么效果',duo:'双重祝福前置是什么',identity:'指哪个形态',number:'各品质伤害',
  unlock:'怎么解锁',cost:'升满要多少泰坦血',weapon:'有哪些专属和互斥强化',relock:'为什么又锁了',surface:'怎么办',bond:'怎么解心锁'};
let count=0;
const review=createReviewer({group:42,lookup:()=>null,proof,ledger:{record(){},preference(){return null}},ask:async()=>({related:false})});
const gateRefs={total:0,verified:0,relocated:0};
for(const r of cards){
  if(r.game==='hades2'&&r.intent==='duo'){
    gateRefs.total++;
    const lines=proof.exact('哈2'+r.names[0]+'双重祝福前置是什么')?.evidence?.gateLines;
    if(lines){
      gateRefs.verified++;
      if(!r.sources.includes('hades2/Scripts/TraitData.lua:'+lines.join('-')))gateRefs.relocated++;
    }
    else failures.push({name:r.names[0],reason:'unverified-gate-reference'});
  }

  const version=r.game==='hades1'?1:2;
  const forms=process.argv.includes('--all')?r.names:r.names.slice(0,1);
  for(const name of new Set(forms)){
    const category=stats[r.intent]??={total:0,correct:0,missing:0,wrong:0};
    category.total++;count++;
    const suffix=r.intent==='cost'&&version===2?'需要哪些材料':patterns[r.intent];
    const q='哈'+version+name+suffix;
    const event={group_id:42,self_id:1,user_id:10+count,message_id:count,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
    let answer='';
    const result=await review.reply({event,question:q,send:async text=>{answer=text;return {ok:true}}});
    const correct=answer.includes(r.answer)&&answer.startsWith(version===1?'【一代】':'【二代】');
    if(correct)category.correct++;
    else {
      const reason=result?.source==='kb'?'wrong':'missing';
      category[reason]++;
      failures.push({q,reason,issues:result?.issues||[],card:proof.exact(q)?.tag});
    }
  }
}
console.log(JSON.stringify({count,stats,gateRefs,failures:failures.slice(0,20)},null,1));
if(failures.length)process.exitCode=1;
