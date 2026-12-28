import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {addIcons,describeImage} from './v31-vision.js';
import {panelDetail,fillPanel,panelMatch,separatePage,hudNames} from './v31-panels.js';
import {enableVision,secondPanel} from './hades-live.js';
import {queryRuns} from './hades-runs.js';
import {currentAnswer} from './v31-editions.js';

const oath={game:2,mode:'tray',pact:'躁乱之誓2、猖獗之誓2、缠怨之誓2、尖牙之誓2、傲慢之誓2',oathCost:18,fear:18};
const hand={game:2,mode:'tray',active:['女术士','月亮','神性'],cards:['女术士','月亮','神性','逆子'],cardCost:5};
const run=()=>({game:2,weapon:'斧4',aspect:'涅伽尔形态',time:'21:10.13',level:18,arcana:'已用悟性25',mirror:'',boons:'心动打击',pact:''});
const event=(ids=[1])=>({group_id:42,user_id:2,self_id:1,message_id:76,message:[{type:'at',data:{qq:1}},
 {type:'text',data:{text:'这局哪些牌，誓约怎么点的？'}},...ids.map(id=>({type:'image',data:{url:'https://multimedia.nt.qq.com.cn/download?index='+id}}))]});
const buffer=(i,w=1920,h=1080)=>{
 const b=Buffer.alloc(30,i);
 Buffer.from('89504e470d0a1a0a','hex').copy(b);b.writeUInt32BE(w,16);b.writeUInt32BE(h,20);return b;
};
function temp(t){
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-panels-'));
 t.after(()=>fs.rmSync(root,{recursive:true,force:true}));return root;
}
function reader(fn){return Object.assign(fn,{games:[1,2],panels:['arcana','oath']})}
test('a visible card is not assumed to be equipped; separate pages cannot enrich wins',()=>{
 const altar={...hand,mode:'altar'};
 assert.equal(addIcons(run(),altar),false);
 const text=describeImage(separatePage(altar));
 assert.match(text,/已装备 3 张/);assert.doesNotMatch(text,/逆子/);
 assert.match(describeImage(separatePage({...oath,mode:'shrine'})),/未计入通关/);
 assert.equal(panelDetail({...oath,pact:'躁乱之誓1、躁乱之誓2'}),null);
 assert.equal(panelDetail({...oath,pact:'恶意[CQ:at]'}),null);
 assert.equal(panelDetail({...oath,pact:'痛苦之誓8'}),null);
 assert.equal(addIcons({...run(),level:5},oath),false);
 const zero={...hand,active:[],cardCost:0,mode:'altar'};
 assert.doesNotMatch(describeImage(separatePage(zero)),/辨认到已装备/);
});
test('tray requires a confirmed win before retrieval, plus agreement on fear and time',()=>{
 const full={game:2,title:'胜利',time:'21:10.13'},b={time:'21:10.13',level:18};
 const r=secondPanel(full,b,null,oath,[]);
 assert.ok(r);assert.equal(secondPanel(full,{...b,level:17},null,oath,[]),null);
 assert.equal(secondPanel(full,b,null,{...oath,mode:'shrine'},[]),null);
 assert.equal(addIcons(r,hand),true);
 assert.equal(r.activeCards,'女术士、月亮、神性');
 assert.match(queryRuns([r],'哈2 18恐惧卡牌截图',null),/女术士、月亮、神性/);
 const t=run();
 assert.equal(fillPanel(t,r),true);assert.equal(t.boons,'心动打击');
 assert.equal(panelMatch([t,{...t}],r),null);
 assert.equal(panelMatch([t],{...r,level:null}),null);
 assert.equal(panelMatch([t],{...r,weapon:'杖1'}),null);
 assert.equal(panelMatch([t],{...r,activeCards:'猎手'}),null);
 assert.equal(fillPanel(t,{...r,time:'21:10.12'}),false);
});
test('a panel and a single card can be read without a model response or a stored run',async t=>{
 const root=temp(t),runs=[];
 const v=enableVision(root,42,runs,{icons:reader(async b=>b[29]===1?{...hand,mode:'altar'}:{game:2,mode:'single',cards:['恋人']}),
  download:async url=>url.endsWith('1')?buffer(1):buffer(2,162,252),analyze:async()=>{throw Error('must not query model')}});
 const e=event([1,2]);v.enqueue(e);
 const answer=await v.imageReply(e);
 assert.match(answer,/已装备 3 张/);assert.match(answer,/恋人/);assert.match(answer,/无法判断/);
 assert.equal(runs.length,0);assert.equal(v.stats.failed,0);
 assert.ok(!fs.existsSync(path.join(root,'auto-42.json')));
});
test('same-run tray details survive restart separately from the original archive',async t=>{
 const root=temp(t),rows=[run()];
 const options={icons:reader(async()=>hand),download:async()=>buffer(3),analyze:async()=>({...run(),auto:true})};
 const v=enableVision(root,42,rows,options),e=event();v.enqueue(e);await v.drain();
 assert.equal(rows.length,1);assert.equal(rows[0].activeCards,'女术士、月亮、神性');
 const second=[run()];enableVision(root,42,second,options);
 assert.equal(second[0].activeCards,'女术士、月亮、神性');assert.equal(second.length,1);
 assert.doesNotMatch(fs.readFileSync(path.join(root,'auto-42.json'),'utf8'),/http|user_id|逆子/);
});
test('Hades I translation overlay is scoped and source thresholds are exact',t=>{
 const root=temp(t);
 fs.writeFileSync(path.join(root,'hud-zh.json'),JSON.stringify({schema:1,labels:{'敌血+30%':'广播体操（敌血+30%）','旧名':'[CQ:at]'}}));
 const f=hudNames(root);const r={game:1,pact:'敌血+30%、旧名'};
 assert.equal(f(f(r)).pact,'广播体操（敌血+30%）、旧名');
 assert.equal(f({game:2,pact:'敌血+30%'}).pact,'敌血+30%');
 assert.match(currentAnswer('一代自信满满需要满血吗').answer,/高于 80%/);
 assert.match(currentAnswer('哈1深渊之血有什么效果').answer,/移动速度和造成的伤害/);
 assert.equal(currentAnswer('哈2深渊之血有什么效果'),null);
});
