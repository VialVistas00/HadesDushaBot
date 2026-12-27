import { duoAnswer } from './v3-duo.js';
import fs from 'node:fs';
import path from 'node:path';

const compact=s=>String(s).normalize('NFKC').toLowerCase().replace(/[\s，,、·。?？!！「」《》：:]/gu,'');
const version=/(?:哈迪斯|黑帝斯|哈|hades)\s*(ii(?![a-z])|i(?![a-z])|[12一二])(?:代)?|(?:第)?([一二12])代/gi;
export function scopeQuestion(s){
  const seen=new Set();
  const raw=s.normalize('NFKC').replace(version,(_,a,b)=>{
    const g=/^(ii|二|2)$/i.test(a||b)?2:1;
    seen.add(g);return (g===2?'二代':'一代');
  });
  return {game:seen.size===1?[...seen][0]:0,cross:seen.size>1,query:raw};
}
export function constrainAnswer(s,game){
  if(!game)return s;
  const parts=String(s).split(/(?=【[一二]代】)/u).filter(x=>x.trim());
  if(parts.length>1&&parts.every(x=>/^【[一二]代】/.test(x))) {
    const hit=parts.filter(x=>x.startsWith(game===1?'【一代】':'【二代】'));
    if(hit.length)return hit.join('').trim();
  }
  return s;
}

// Only anchored patterns are permitted. A name occurring in an unrelated
// sentence, a comparison or a usage question is never enough to assert a fact.
const patterns=[
  ['bond',/^(.{2,35}?)(?:的)?(?:怎么解心锁|心锁怎么解|锁心怎么解|好感度?怎么解锁|怎么解锁好感度?|好感度?攻略|好感度?|怎么送仙酒|送仙酒|羁绊怎么解锁|伴偶怎么拿)$/],
  ['surface',/^(.{2,35}?)(?:怎么解开|怎么解除|怎么解锁|需要什么材料|如何解锁|怎么解决|怎么办|怎么做)$/],
  ['insufficient',/^(.{2,35}?)(?:最早是在哪个补丁加入的|是什么时候加入的|哪一版加入的|发布日期)$/],
  ['weapon',/^(.{2,35}?)(?:有哪些专属和互斥强化|的?专属锤子|的?互斥强化|的?锤子互斥)$/],
  ['duo',/^(.{2,35}?)(?:双重祝福|双重)?(?:的?前置(?:条件)?(?:是什么|有哪些)?|怎么出|怎么拿到|如何触发)$/],
  ['cost',/^(.{2,35}?)(?:升满|升到满级|满级|升到五级|升级|升满级)(?:总共|一共)?(?:要|需要|消耗)?(?:多少|几滴)(?:滴)?(?:泰坦之?血|血)$/],
  ['cost',/^(.{2,35}?)(?:需要哪些材料|要什么材料|解锁材料)$/],
  ['identity',/^(.{2,35}?)(?:指哪个形态|是哪个形态|是哪把武器|是啥|是什么形态)$/],
  ['unlock',/^(.{2,35}?)(?:的?解锁条件(?:是什么)?|如何解锁|怎么解锁|如何开启|怎么开启|怎么开)$/],
  ['number',/^(.{2,35}?)(?:的)?(?:反弹窗口|反弹时间|反弹|初始冲刺伤害|各品质伤害|初始伤害|伤害|持续时间|持续)(?:是)?(?:为多少|多少秒|多少|几秒|持续多久|多久)?$/],
  ['effect',/^(.{2,35}?)(?:的?效果(?:是什么|如何)|有什么效果|效果|有什么用|有啥用|是什么效果|效果是啥|的作用是什么|作用|怎么生效)$/],
  ['relock',/^(.{2,35}?)(?:怎么又锁了|为什么又锁了)$/]
];
export function createEvidence(cards,deferred=[]){
  const index=new Map(),banned=new Set(deferred.filter(x=>x.status==='deferred').map(x=>compact(x.name)));
  const aspects=cards.filter(r=>r.intent==='weapon'&&r.sources?.length&&r.names?.length);
  const allNames=new Map();
  let size=0;
  for(const r of cards){
    if(!['hades1','hades2'].includes(r?.game)||!r.answer||!r.sources?.length||!Array.isArray(r.names))continue;
    const g=r.game==='hades1'?1:2;
    for(const name of new Set(r.names.map(compact))){
      if(name.length<2||banned.has(name))continue;
      if(name.length>=3&&/^[一-龥a-z0-9]+$/.test(name)){
        const list=allNames.get(name)||new Set();
        list.add(r.names[0]);allNames.set(name,list);
      }
      const key=r.intent+'|'+name;
      const row={game:g,name:r.names[0],answer:r.answer,intent:r.intent};
      if(!index.has(key))index.set(key,[]);
      index.get(key).push(row);
    }
    size++;
  }
  function identify(s){
    const q=compact(s);
    const hits=[];
    for(const [name,canonical] of allNames){
      if(canonical.size===1&&q.includes(name))hits.push([name,[...canonical][0]]);
    }
    const longest=hits.filter(([n])=>!hits.some(([m])=>m!==n&&m.includes(n)));
    return [...new Set(longest.map(([,v])=>v))].slice(0,3);
  }
  function exact(s){
    if(/哪(?:一)?代.{0,6}(热度|恐惧).{0,6}(?:最高|更高|上限)|热度和恐惧能(?:直接)?比较吗/.test(s)){
      const answer='一代用热度，二代用恐惧，两套限制和计分方式不同，不能直接用数字比难度。如果要查实战记录，可以问“一代最高热度战绩”或“二代最高恐惧战绩”。';
      return {tag:'热度 恐惧',intent:'comparison',answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'difficulty-systems'}};
    }
    const scope=scopeQuestion(s);
    if(scope.cross){
      const cross=compact(scope.query).replace(/一代|二代|哈迪斯/g,'');
      const match=cross.match(/^(.{2,16}?)(?:和|与|跟|相比|对比)(.{0,16}?)(?:的)?(?:效果|伤害|数值|机制|作用)?(?:一样吗|区别|有什么不同|有何区别|有什么区别|区别是什么|不同点是什么)$/);
      if(!match||match[2]&&match[2]!==match[1])return null;
      const kind=/伤害|数值/.test(cross)?'number':'effect';
      const pair=index.get(kind+'|'+match[1])||[];
      if(pair.length!==2||pair[0].game===pair[1].game)return null;
      const answer=[...pair].sort((a,b)=>a.game-b.game).map(r=>'【'+(r.game===1?'一':'二')+'代】'+r.answer).join('\n');
      return {tag:pair[0].name,intent:kind,answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'cards-v5-comparison'}};
    }
    let q=compact(scope.query).replace(/^(?:请问|查一下|帮我查|请教|想问一下)?(?:一代|二代)?/,'');
    if(scope.game)q=q.replace(/^的/,'');
    q=q.replace(/^(?:请问|请教|帮我查一下|新手问下)/,'').replace(/[呀呢啊嘛]$/,'');
    if(/^(?:雅典娜的?|慧神)?神圣冲刺(?:能反弹|反弹)?(?:几秒|持续几秒|多久|持续多久|反弹窗是多少秒)$/.test(q)){
      q='神圣冲刺反弹持续多久';
    }
    if(!/名人堂|截图|哪个更|对比|比较|攻略|群文件|资料|旧版/.test(q)){
      if(scope.game!==1){
        if(/^(?:哈迪斯)?(?:怎么|如何|咋|怎样)(?:去|到|上|进入)地表(?:路线)?$|^地表(?:路线)?(?:怎么去|怎么走|上不去|怎么上|进不去)$/.test(q))q='地表怎么解锁';
        if(/^地表(?:为啥|为什么)?(?:持续|一直)?(?:扣血|掉血|掉生命|流血)(?:怎么办|怎么解决|怎么解除)?$/.test(q))q='地表掉血怎么办';
        if(/^(?:打完|击败)(?:堤丰|提丰)地表(?:又|重新)锁了$/.test(q))q='地表路线为什么又锁了';
      }
      if(/能出|不能出|能不能|能拿|不能拿|互斥|冲突|兼容|能选|不出|可以出|同时选|搭配吗/.test(q)&&!/有哪些|专属和互斥/.test(q)){
        const matches=[];
        for(const r of aspects){
          const g=r.game==='hades1'?1:2;
          if(scope.game&&scope.game!==g)continue;
          const names=r.names.map(compact).filter(n=>n.length>=2&&q.includes(n));
          if(!names.length)continue;
          for(const field of ['blocked','requires'])for(const item of r[field]||[]){
            if(!q.includes(compact(item)))continue;
            const type=field==='blocked'?'不能同时选，游戏配置明确互斥':'可用，这是该形态的专属联动，仍需满足其他前置';
            const tag=r.names[0]+' '+item;
            const answer='【'+(g===1?'一代':'二代')+'】'+type+'：'+r.names[0]+'与「'+item+'」。';
            matches.push({tag,intent:'weapon',answer,related:true,evidence:{game:g,chars:answer.length,grounded:true,retrieval:'cards-v5-compatibility'}});
          }
        }
        if(matches.length===1)return matches[0];
      }
    }
    // Hades 1: TraitData.lua 20267–20320, Powers.lua 7–11 and
    // HelpText.zh-CN.sjson 2828–2840. Only the two endpoints are asserted.
    if(scope.game!==2&&/^(?:剑二|剑2|涅墨西斯形态|涅墨西斯剑)(?:的|满级|普攻|特攻后)*(?:暴击率|暴击概率|暴击几率|暴击持续)(?:是|有|加|为)?(?:多少|几点|几秒|多久)?$/.test(q)){
      const answer='【一代】剑2（涅墨西斯）用特攻后，接下来的 3 秒内普攻获得额外暴击率，一级加 15%，满级加 30%。';
      return {tag:'剑2 暴击',intent:'number',related:true,answer,evidence:{grounded:true,game:1,chars:answer.length,retrieval:'verified-trait'}};
    }
    for(const [intent,re] of patterns){
      const m=q.match(re);if(!m)continue;
      const name=m[1];
      if(banned.has(name))return null;
      const bucket=intent==='insufficient'?['effect','identity','weapon']:[intent];
      for(const kind of bucket){
        const rows=(index.get(kind+'|'+name)||[]).filter(r=>!scope.game||r.game===scope.game);
        if(!rows.length)continue;
        if(new Set(rows.map(r=>r.game)).size!==rows.length)return null;
        const tag=rows.map(r=>r.name).join('/').slice(0,55);
        if(intent==='insufficient')return {insufficient:true,tag,intent};
        if(kind==='number'&&/持续|秒|多久|窗口/.test(q)&&!rows.every(r=>/秒/.test(r.answer))){
          if(!scope.game&&rows.some(r=>/秒/.test(r.answer))){
            const answer=rows.map(r=>'【'+(r.game===1?'一':'二')+'代】'+(/秒/.test(r.answer)?r.answer:'现有资料未列出持续时间。')).join('\n');
            return {tag,intent,answer,related:true,evidence:{game:0,chars:answer.length,grounded:true,retrieval:'cards-v5-comparison'}};
          }
          return {insufficient:true,tag,intent};
        }
        const answer=rows.map(r=>'【'+(r.game===1?'一代':'二代')+'】'+r.answer).join('\n');
        return {tag,intent,answer,related:true,evidence:{game:scope.game||undefined,chars:answer.length,grounded:true,retrieval:'cards-v5-exact',intent}};
      }
    }
    if(/旧版|抢先|资料|攻略|群友|群文件|历史|改动|加入|版本|补丁|名人堂|战绩|截图/.test(q))return null;
    const duo=duoAnswer(s,cards);
    if(!duo)return null;
    const names=Array.from(duo.answer.matchAll(/「([^」]{2,15})」/g),m=>m[1]);
    return {...duo,tag:names.slice(0,2).join(' ')||'双重祝福'};
  }
  return {size,exact,identify};
}
export function loadEvidence(dir){
  if(!dir)return null;
  const read=f=>JSON.parse(fs.readFileSync(path.join(dir,f),'utf8').replace(/^\uFEFF/,''));
  return createEvidence(read('cards.json'),read('dynamic_audit.json'));
}
