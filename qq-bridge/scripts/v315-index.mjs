import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {buildQueryIndex} from './v314-query-index.mjs';
const base=fileURLToPath(new URL('../../hades-kb/',import.meta.url));
const {weapons,slots}=buildQueryIndex();
const cards=JSON.parse(fs.readFileSync(path.join(base,'v5/cards.json'),'utf8'));
const files={},skills={};
function check(ref){
 const [file,range]=ref.split(':');
 const data=fs.readFileSync(path.join(base,'raw',file),'utf8').replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
 const [lo,hi]=range.split('-').map(Number);
 if(!lo||lo>data.split('\n').length||hi>data.split('\n').length)throw Error(ref);
 files[file]=createHash('sha256').update(data).digest('hex');
 return file;
}
for(const [key,w] of Object.entries(weapons)){
 const refs=w.refs.map(r=>'hades'+w.game+'/'+(r.includes('.lua:')?'Scripts/':'Game/Text/zh-CN/')+r);
 w.files=[...new Set(refs.map(check))];
}
for(const [code,entries] of Object.entries(slots))for(const e of entries){
 const row=cards.find(c=>c.game==='hades'+e.game&&c.intent==='effect'&&c.names[0]===e.name);
 if(!row)throw Error(e.name);
 const aliases=[...e.aliases];
 if(e.game===2&&code[1]==='特')aliases.push(code[0]+'绝',code[0]+'绝技');
 if(e.game===2&&code[1]==='蓝')aliases.push(code[0]+'汇',code[0]+'汇流');
 skills[e.game+code]={name:e.name,game:e.game,aliases,slot:code[1],effect:row.answer,refs:row.sources,files:[...new Set(row.sources.map(check))]};
}
const out=JSON.stringify({weapons,skills,files})+'\n';
const file=new URL('../src/v315-index.json',import.meta.url);
if(process.argv.includes('--check')){
 if(fs.readFileSync(file,'utf8')!==out)throw Error('index drift');
}else fs.writeFileSync(file,out);
console.log(Object.keys(weapons).length,Object.keys(skills).length,Object.keys(files).length)
