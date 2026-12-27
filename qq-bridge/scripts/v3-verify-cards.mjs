import fs from 'node:fs';
import path from 'node:path';
import {createReviewer} from '../src/v3-review.js';
import {loadEvidence} from '../src/v3-evidence.js';

const dir=path.resolve(process.argv[2]||'../hades-kb/v5');
const dataset=fs.readFileSync(path.join(dir,'validation_v5.jsonl'),'utf8').trim().split(/\r?\n/).map(JSON.parse);
const proof=loadEvidence(dir);
if(!proof||!proof.size||!dataset.length)throw Error('Empty validation input');
let unsupported=0,costs=0,standard=0,failed=0,calls=0;
const review=createReviewer({group:'42',lookup:()=>null,proof,ledger:{preference(){},record(){},feedback(){}},ask:async()=>{calls++;throw Error('Offline testing')}});
for(const [n,r] of dataset.entries()){
  const question=r.question;
  const event={group_id:42,user_id:n+2,self_id:1,message_id:n+1,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:question}}]};
  let text='';
  const result=await review.reply({question,event,send:async answer=>{text=answer;return {ok:true}}});
  const correctGame=text.startsWith(r.game==='hades2'?'【二代】':'【一代】');
  const sent=result?.status==='sent';
  if(sent&&r.kind==='insufficient'&&result.source==='fallback'&&!result.error&&/没列出/.test(text)){unsupported++;continue}
  if(sent&&result.source==='kb'&&correctGame&&text.includes(r.answer)){standard++;continue}
  if(sent&&correctGame&&r.kind==='cost'&&/滴/.test(r.answer)){
    const total=+(r.answer.match(/共需\s*(\d+)/)||[])[1];
    const series=r.answer.match(/(\d+、){4}\d+/)?.[0];
    if(total>0&&series&&text.includes(series)&&new RegExp('共\\s*'+total+'\\s*滴').test(text)){costs++;continue}
  }
  failed++;console.log(n,r.question,result?.source,result?.issues,text.slice(0,35));
}
console.log(JSON.stringify({catalogue:proof.size,tests:dataset.length,exact:standard,equivalentCosts:costs,correctAbstentions:unsupported,failed,externalCalls:calls}));
if(failed||calls)process.exitCode=1;
