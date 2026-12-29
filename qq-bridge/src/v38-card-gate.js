import {segment} from './v32-video.js';
import {evaluate} from './v3-quality.js';

// Coach templates append timing and risk sentences. Those sentences
// cannot substitute for a playable decision in the alternative itself.
function actionableAlternative(tip){
 if(typeof tip!=='string')return false;
 const advice=tip.split(/替代(?:思路|练法)[:：]/).at(-1).split(/[。！]/,1)[0];
 const movement=/架盾|举盾|留盾|收盾|保留冲刺|留一次冲刺|撤离|后撤|缩短贴身|少换血|补刀|拉开|贴住|集怪|靠墙打|追矛|单冲蓄满|分散挂|穿过一排|少量装弹|分批用|换弹开枪|继续短打|松键|松手接特技|先练|改走侧面/;
 const build=/先拿(?!到|了)|先用|先补|优先(?:升|补|稳|现成)|拿即时战力|就找|井里找|换信物|选防御信物|换防御信物|补(?:强|特攻|普攻|足)|靠击退|靠留盾|用普攻|用普通突刺|可用井里|改拿|强化普攻|看剩余泉水|别为追增伤|照常拿|改[慧海猎冰雷酒爱战][普特投]/;
 return movement.test(advice)||build.test(advice);
}

export function rejectedCards(rows){
 const errors=[];
 for(const [key,x] of Object.entries(rows)){
  if(x.kind==='coach-alternative'&&!actionableAlternative(x.tip)){
   errors.push(key);continue
  }
  const coach=['coach-summary','coach-alternative'].includes(x.kind);
  const subject=coach?x.topic:x.weapon;
  // An alternative may address only a supporting boon. Probe the topic
  // without claiming that its core is missing.
  const q='哈'+x.game+subject+(x.kind==='coach-alternative'?'有什么替代思路':'')+'视频分段笔记';
  const hit=segment(q,x.game,[x]);
  if(!hit||!hit.answer.includes(x.bv)||!hit.answer.includes(x.tip)||segment(q,3-x.game,[x])||segment(q,x.game,[{...x,verified:false}])){
   errors.push(key);continue
  }
  const v=evaluate({question:q,answer:hit.answer,evidence:hit.evidence,source:'kb'});
  if(v.fatal||v.retry||v.score<75||v.issues.some(t=>t.endsWith('_mismatch')))errors.push(key);
 }
 return errors;
}
