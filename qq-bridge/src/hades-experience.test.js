import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {brain} from './hades-brain.js';
import {topic,tips} from './hades-learning.js';
import {loadExperience} from './hades-experience.js';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-pack-'));
const root=path.join(dir,'brain-v2');
fs.mkdirSync(root);
const file=path.join(root,'experience-42.json');
if(process.argv[2]) {
  fs.copyFileSync(process.argv[2],file);
  assert.equal(loadExperience(root,'42').length,55);
} else {
  const cards=[[1,'弓2 50热','五十热'],[2,'塞壬','鼓手'],[1,'炮2','静电'],
    [1,'弓4 酒特攻','酒神'],[1,'盾4 高热','锤子'],[2,'战衣','火箭'],[1,'剑4 连招','第二刀']]
    .map(([game,tags,tip])=>({game,tags:tags.split(' '),tip}));
  fs.writeFileSync(file,JSON.stringify({schema:1,cards}));
}
const learner=brain(dir,'42',topic,tips,s=>/弓|盾/.test(s),async()=>[]);
const ask=(text,g=42,at=true)=>learner({group_id:g,user_id:1,self_id:99,message:[{type:'text',data:{text}},...(at?[{type:'at',data:{qq:99}}]:[])]});
for(const [q,k] of [['群友弓二50热怎么玩','五十热'],['哈2塞壬怎么打','鼓手'],['哈一炮二怎么玩','静电'],['群里弓 4 推荐酒特吗','酒神'],['盾4高热怎么玩','锤子'],['哈2战衣怎么玩','火箭'],['群友剑四连招技巧','第二刀']])assert.ok((await ask(q))?.includes(k),q);
assert.doesNotMatch(await ask('哈2弓二群友怎么玩')||'',/历史讨论/);
assert.equal(await ask('弓二怎么解锁'),null);
assert.equal(await ask('群友弓二怎么玩',43),null);
assert.equal(await ask('群友弓二怎么玩',42,false),null);
console.log('Experience checks passed');
