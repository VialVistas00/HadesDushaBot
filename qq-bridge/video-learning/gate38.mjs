import {segment} from '../../src/v32-video.js';
import {evaluate} from '../../src/v3-quality.js';
import fs from 'node:fs';
const rows=JSON.parse(fs.readFileSync(0,'utf8')),errors=[];
for(const [key,x] of Object.entries(rows)){
 const q='哈'+x.game+x.weapon+'视频分段笔记';
 const hit=segment(q,x.game,[x]);
 if(!hit||!hit.answer.includes(x.bv)||!hit.answer.includes(x.tip)||segment(q,3-x.game,[x])||segment(q,x.game,[{...x,verified:false}])){
  errors.push(key);continue
 }
 const v=evaluate({question:q,answer:hit.answer,evidence:hit.evidence,source:'kb'});
 if(v.fatal||v.retry||v.score<75||v.issues.some(t=>t.endsWith('_mismatch')))errors.push(key);
}
console.log(JSON.stringify(errors))
