import {aspectQuestion} from './v3-aspect-compare.js';
/** Revisit anonymous *topics* only, not original utterances. Does not submit a
 * QQ message, query a model, invoke tools or treat a new hit as a correction. */
import { parseIntent } from './v3-intent.js';
import { evaluate } from './v3-quality.js';

const sources=['runs','guides','experience'];
const tagFor = s => /^(群内通关截图|热度名人堂)/.test(s)?'runs':s.startsWith('群攻略')?'guides':'experience';
export function gapCandidates(turns,now,limit=40){
  const groups=new Map();
  for(const t of turns){
    if(t.status!=='sent'||t.error||t.at<now-7*86400000||t.at>now||t.issues?.includes('unsafe_output'))continue;
    if(t.source!=='fallback'&&!t.negative&&t.score>=75&&!['off_topic','generic','abstain'].includes(t.assessment))continue;
    const intent=parseIntent(t.topic);
    const pair=t.topic.match(/[剑矛盾弓拳炮杖刀斧炬黑骷][1-4]/g);
    if(pair?.length===2&&new Set(pair).size===2&&!/热|恐惧|解锁|面板/.test(t.topic)){
      const q=(intent.game?'哈'+intent.game+' ':'')+pair.join('和')+'区别';
      if(aspectQuestion(q))intent.comparison=q;
    }
    if(!intent.related||!intent.normalized||!intent.queries||!intent.comparison&&!intent.weapon&&!/祝福|镜子|面板|名人堂|神圣冲刺|极端措施|好感|泰坦之血|投弹/.test(intent.normalized))continue;
    const topic=intent.normalized;
    const current=groups.get(topic)||{topic,intent,count:0,latest:0,sources:new Set(),missing:0};
    current.count++;
    if(t.source==='fallback')current.missing++;
    else current.sources.add(t.source);
    current.latest=Math.max(current.latest,t.at);
    groups.set(topic,current);
  }
  return [...groups.values()].sort((a,b)=>b.count-a.count||b.latest-a.latest).slice(0,limit);
}
export function revisit(turns,{lookup,now=Date.now(),limit=40}={}){
  const jobs=gapCandidates(turns,now,limit);
  const queue=[];
  for(const job of jobs){
    const {intent:i,topic,count,missing}=job;
    const hits=[];
    if(i.comparison){
      const a=aspectQuestion(i.comparison);
      const v=evaluate({question:i.comparison,answer:a.answer,source:'kb',evidence:a.evidence});
      if(v.score>=75&&!v.fatal&&!v.retry)hits.push({source:'kb',score:v.score});
    }
    for(const route of sources){
      const query=i.queries[route];
      if(!query||job.sources.has(route)&&missing===0)continue;
      if(i.level!=null&&route!=='runs')continue;
      if(i.intent==='run'&&route!=='runs'||i.intent==='mechanic'||i.intent==='unlock')continue;
      let a;
      try{a=lookup(route,query,i,topic)}catch{continue}
      if(!a||a.includes('旧版本')||tagFor(a)!==route)continue;
      const result=evaluate({question:topic,answer:a,source:route,evidence:{grounded:true,chars:a.length}});
      if(result.score<75||result.fatal||result.retry||result.verdict==='gap')continue;
      hits.push({source:route,score:result.score});
    }
    queue.push({topic,count,missing,status:hits.length?'candidate':'open',hits});
  }
  return {at:now,checked:jobs.length,withCandidate:queue.filter(t=>t.hits.length).length,items:queue};
}
