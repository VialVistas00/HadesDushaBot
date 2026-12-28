import {learnedVideo,videoAnswer} from '../../src/v32-video.js';
import {createReviewer} from '../../src/v3-review.js';
import {loadEvidence} from '../../src/v3-evidence.js';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
if(process.argv[2]){
 const dir=pathToFileURL(path.resolve(process.argv[2])+path.sep);
 const [x]=Object.values(JSON.parse(fs.readFileSync(new URL('approved.json',dir))));
 const q='B站'+x.weapon+'最新打法';
 assert.ok(learnedVideo(q,x.game,dir)?.answer.includes(x.bv));
 assert.equal(learnedVideo(q,3-x.game,dir),null);
 process.exit(0);
}
const engine=createReviewer({group:42,proof:loadEvidence('D:/hades-kb/v5'),lookup:()=>null,ledger:{record(){},preference(){return null},feedback(){}},ask:async()=>({related:false})});
let i=0;
for(const q of ['B站学习进度','B站盾三最新打法']){
 const event={group_id:42,user_id:++i+10,self_id:1,message_id:i,message:[{type:'at',data:{qq:1}},{type:'text',data:{text:q}}]};
 let a='';
 const entry=await engine.reply({event,question:q,send:async s=>{a=s;return {ok:true}}});
 console.log(entry?.source,entry?.issues,a);
 assert.equal(a,videoAnswer(q).answer);
}
engine.close()
