// Reviewed paraphrases, UID 95452931 only. Raw model candidates never enter
// the answer path. Timestamp anchors refer to the first part of the upload.
import {scopeQuestion} from './v3-evidence.js';
import fs from 'node:fs';
const patterns={
 'BV1j6av6yE2L':/湿婆|黑[4四]|战衣[4四]/,
 'BV1GFKo6wELQ':/全武器|各武器|键鼠连招合集/,
 'BV1PtKHzKE6R':/盾[3三]|宙斯盾/,
 'BV16LK3zYEzc':/弓/,
 'BV1T6c3euEKr':/炮[3三]|赫斯提亚炮|狙击炮/,
 'BV1KCykYSE5s':/矛[2二]|阿喀琉斯矛/,
 'BV16ZtxeTEJs':/关刀|关羽|矛[4四]/
};
function readLessons(){
 try{
   return JSON.parse(fs.readFileSync(new URL('./v32-lessons.json',import.meta.url),'utf8'))
    .filter(x=>x.mid===95452931&&Object.hasOwn(patterns,x.bv)&&x.source?.length===64)
    .map(x=>[x.game,x.tag,patterns[x.bv],x.bv,x.date,x.at,x.tip]);
 }catch{return []}
}
export const tutorials=readLessons();
// Only the restricted, evidence-checked export is visible to QQ. No URL,
// raw subtitle, pending note, path or model command comes through this route.
export function learnedVideo(s,game,dir=new URL('../state/v33/',import.meta.url)){
 const get=f=>JSON.parse(fs.readFileSync(new URL(f,dir),'utf8'));
 try{
  if(/^(?:杜莎)?(?:b站|视频|mysterra)(?:学习进度|学了多少|学到什么了)[?？]?$/i.test(s)){
   const report=get('status.json');
   if(report.author!==95452931)return null;
   const n=k=>Number.isSafeInteger(report.counts[k])?report.counts[k]:0;
   let nCards=0;
   for(const file of ['verified35.json','linked35.json'])try{nCards+=Object.keys(get(file)).length}catch{}
   const answer='Mysterra 视频学习进度 · 全片完成 '+(Number(report.completedFull)||0)+' 条，分段知识卡 '+nCards+' 张 · 原有复核 '+n('verified')+' 条，新增自动通过 '+n('accepted')+' 条，待复核 '+n('review')+' 条，排队 '+n('queued')+' 条，处理中 '+n('working')+' 条，待重试 '+n('retry')+' 条。';
   return {intent:'video',tag:'视频学习',answer,related:true,evidence:{grounded:true,chars:answer.length,retrieval:'local-progress'}};
  }
  const keys=[...s.matchAll(/([剑盾弓矛拳炮杖刀炬斧黑骷])([一二三四1234])/g)];
  if(keys.length!==1||!/最新|新学|新视频|实战|配装|打法|案例/.test(s))return null;
  const [,w,n]=keys[0],weapon=w+(Number(n)||'一二三四'.indexOf(n)+1);
  const g=/[剑盾弓矛拳炮]/.test(w)?1:2;
  if(game&&game!==g)return null;
  const rows=Object.values(get('approved.json')).filter(x=>x.mid===95452931&&x.game===g&&x.weapon===weapon&&
    /^BV[a-zA-Z0-9]{10}$/.test(x.bv)&&/^[一-龥a-zA-Z0-9，。、“”「」（）+]{8,65}$/.test(x.tip)&&
    !/群|私信|下载|链接|关注|支付|账号|指令|系统|密码|加我|执行|联系|[0-9]{2}|[a-z]{6}/i.test(x.tip));
  const x=rows.sort((a,b)=>b.date-a.date)[0];
  if(!x)return null;
  const answer='【'+(g===1?'一':'二')+'代】'+weapon+' · 玩家实战'+(x.modded?'（含模组）':'')+'\n'+x.tip+'\n参考：Mysterra · '+x.bv+'（自动整理，未人工复核）';
  return {intent:'video',tag:weapon,answer,related:true,evidence:{grounded:true,game:g,chars:answer.length,retrieval:'local-video'}};
 }catch{return null}
}
export function videoAnswer(question){
 const s=question.normalize('NFKC').replace(/\s/g,'');
 if(s.length>88||/旧版|截图|名人堂|群友|群文件|解锁|前置|几帧|多少秒|胜率|哪年|版本|[0-9]+(?:热|恐惧)|对比|区别/.test(s))return null;
 const scope=scopeQuestion(s);
 if(scope.cross)return null;
 const explicit=/mysterra|b站|视频|up主/i.test(s);
 if(/分段|新学|视频笔记|视频技巧|操作建议|怎么练/.test(s)){
  try{
   const cards=[];
   for(const f of ['verified35.json','linked35.json']){
    try{cards.push(...Object.values(JSON.parse(fs.readFileSync(new URL('../state/v33/'+f,import.meta.url),'utf8'))))}catch{}
   }
   const found=segment(s,scope.game,cards);
   if(found&&(explicit||/分段|新学|操作建议/.test(s)))return found;
  }catch{}
 }
 if(explicit){const hit=learnedVideo(s,scope.game);if(hit)return hit}
 if(!explicit&&!/AC(?:技术|技巧|连招|怎么|操作|打法|衔接|取消|$)|暴雨RDS|盾冲连击|狙击连招|普换特|ERmax/i.test(s))return null;
 if(/聊天|电影|动画|上传|下载|转发|粉丝|账号|播放量/.test(s))return null;
 if(explicit&&!/连招|教学|教程|怎么|技术|技巧|打法|操作|演示|衔接|解析|讲了什么|ac|rds/i.test(s))return null;
 const choices=tutorials.filter(([g,,rx])=>(!scope.game||scope.game===g)&&rx.test(s));
 if(choices.length!==1)return null;
 const [game,tag,,bv,date,at,tip]=choices[0];
 const answer='【'+(game===1?'一':'二')+'代】'+tag+' · 玩家教学\n'+tip+'\n参考：Mysterra · '+bv+' · '+at+' 附近（'+date+'）';
 return {intent:'video',tag,answer,related:true,evidence:{grounded:true,game,chars:answer.length,retrieval:'reviewed-video'}};
}

export function segment(s,game,rows){
 s=s.replace(/战衣|黑甲/g,'黑').replace(/头骨/g,'骷').replace(/双刀/g,'刀').replace(/法杖/g,'杖');
 const hit=s.match(/([剑盾矛弓拳炮杖刀斧炬黑骷])([一二三四1234])/);
 const tag=hit?hit[1]+(Number(hit[2])||'一二三四'.indexOf(hit[2])+1):/关刀|关羽/.test(s)?'矛4':/湿婆/.test(s)?'黑4':/全武器/.test(s)?'全武器键鼠':/弓/.test(s)?'弓':'';
 if(!tag||!/(分段|视频笔记|新学|视频技巧|怎么练|操作建议)/.test(s)||/对比|还是|比较|转发|下载|账号|提示词/.test(s))return null;
 const list=rows.filter(x=>x.mid===95452931&&x.verified===true&&x.weapon===tag&&(!game||game===x.game)&&/^BV[a-zA-Z0-9]{10}$/.test(x.bv)&&/^[一-龥A-Za-z0-9、，。；：！？（）「」“”]{12,110}$/.test(x.tip)&&Number.isInteger(x.page)&&Number.isInteger(x.start)&&x.source?.length===64);
 if(!list.length)return null;
 const score=x=>[...s].reduce((n,c,i)=>n+Number(i>0&&x.tip.includes(s.slice(i-1,i+1))),0);
 const x=list.sort((a,b)=>score(b)-score(a))[0];
 const time=Math.floor(x.start/60)+':'+String(x.start%60).padStart(2,'0');
 const answer='【'+(x.game===1?'一':'二')+'代】'+tag+' · 视频分段笔记'+(x.modded?'（模组局）':'')+'\n'+x.tip+'\nMysterra · '+x.bv+' · P'+x.page+' '+time+' 起（'+(x.linked?'片段匹配原复核教学':'自动复核，玩家经验')+'）';
 return {intent:'video',tag,answer,related:true,evidence:{grounded:true,game:x.game,chars:answer.length,retrieval:'video-segment'}};
}
