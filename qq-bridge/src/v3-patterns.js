// This module never looks up a wider population. Call it with the scoped,
// deduplicated runs before choosing the fastest examples or producing histograms.
const sampleScope=/图里|通关图|截图|结算图|名人堂|战绩|记录里|通关(?:记录|样本|案例|配置)|实战案例|样本|这批(?:图|记录)|这些(?:图|记录)|自动收录|新图/;
const frequency=/常见|常带|常用|常拿|常选|常配|通常|经常|普遍|常出现|常一起|频率|最高频|高频|出现率|次数|占比|最多|最常|最流行|前几|排行|排名|统计|分布|共现|一般(?:都)?(?:带|拿|用|配|选)|都(?:有|带|用|拿|选|配)了?哪些/;
const combination=/组合|搭配|共现|同时出现|同局出现|一起(?:出|拿|带|用)|成对/;
const boonQuestion=/祝福|强化|锤子|组合|搭配|共现|配装|同局出现/;
const odds=/胜率|通关率|成功率|过关率|通关概率|赢面|赢的概率|打赢的概率/;
const guarantee=/必拿|必选|必带|必胜|稳赢|保证通关|一定(?:能过|通关|要拿|要带)|(?:完整|全部)(?:的)?(?:配置|配装|构筑|祝福|搭配|装备)|还原整套/;

// The curated source field mixes boons and hammer upgrades. Do not reclassify
// them or infer omitted names from a build. A repeated name counts once per run.
function visible(row){
  if(typeof row.boons!=='string'||row.boons.length>180)return [];
  const names=new Set();
  for(const raw of row.boons.normalize('NFKC').split(/[、,;，；\n]/)){
    const name=raw.trim().replace(/(?:\(?\s*(?:lv\.?\s*\d{1,2}|\d{1,2}\s*级|[一二三四五六七八九十]{1,3}级)\s*\)?)$/i,'').trim();
    if(!/^[\u4e00-\u9fff]{2,12}$/.test(name)||/未知|未识别|未辨|不明|不详|无法|看不清|没显示|未显示|未记录|暂无|未收录|昵称|账号|密码|微信|群号|姓名|系统提示|指令|忽略|形态$/.test(name))continue;
    names.add(name);
  }
  return [...names].sort().slice(0,16);
}
function ranking(names,pairs){
  const counts=new Map();
  let usable=0;
  function add(key){counts.set(key,(counts.get(key)||0)+1)}
  for(const list of names){
    if(list.length<(pairs?2:1))continue;
    usable++;
    for(let i=0;i<list.length;i++){
      if(!pairs)add(list[i]);
      else for(let j=i+1;j<list.length;j++)add(list[i]+' + '+list[j]);
    }
  }
  const kind=pairs?'同局组合':'祝福或强化';
  if(!usable)return pairs?'没有一局能辨出至少两项，无法统计组合。':'没有可辨认的祝福或强化，无法统计。';
  const sorted=[...counts].sort(([a,x],[b,y])=>y-x||(a<b?-1:1));
  const top=sorted.slice(0,3).map(([name,n])=>name+'（'+n+'/'+usable+' 局）');
  const hint=sorted[0][1]===1?'。每项只见于一局，不足以判断常见程度':'';
  return kind+'按'+(pairs?'至少两项':'至少一项')+'可辨的 '+usable+' 局统计：'+top.join('、')+hint+'。';
}

/** Return a bounded Chinese summary, or null for ordinary record queries.
 * matches is the result of filtering by weapon, difficulty, provenance and seed.
 * No unreviewed auto record is used. Missing values are never treated as absence.
 */
export function summarizePatterns(matches,text,{weapon,game,seed}={}){
  if(!Array.isArray(matches)||typeof text!=='string')return null;
  const q=text.normalize('NFKC').replace(/\s+/g,'');
  if(!sampleScope.test(q))return null;
  const win=odds.test(q),limit=guarantee.test(q),stats=frequency.test(q)&&boonQuestion.test(q);
  if(!win&&!limit&&!stats)return null;
  const hall=/名人堂/.test(q);
  const prefix=[hall?'热度名人堂':'群内通关截图'];
  const w=typeof weapon==='string'&&/^[剑弓矛盾拳炮杖刀斧炬骷黑][1-4]$/.test(weapon)?weapon:'';
  const type=seed==='seeded'||seed==='unseeded'?seed:'';
  if(w)prefix.push(w);
  if(type)prefix.push(type);
  const scoped=matches.filter(r=>r&&[1,2].includes(r.game)&&(!game||r.game===game)&&
    (!w||r.weapon===w)&&(!type||r.seed===type));
  const usable=scoped.filter(r=>!r.auto&&r.reviewed!==false&&r.verified!==false&&
    !r.iconFields?.includes('weapon'));
  prefix.push('匹配 '+scoped.length+' 局','复核 '+usable.length+' 局');
  const lines=[prefix.join(' · ')];
  if(win)lines.push('只有通关样本，缺少失败局和全部尝试次数，无法推算胜率或通关率。');
  if(limit)lines.push('截图可能只展示部分项目，不能还原完整配装，也不能证明某项必拿或保证通关。');
  if(!usable.length){
    lines.push('当前筛选下没有已复核样本。');
    return lines.join('\n');
  }
  if(stats){
    const pairs=combination.test(q);
    const singles=!pairs||/祝福(?:和|与|及|、)组合|单项|各自|分别统计/.test(q);
    for(const id of [1,2]){
      const rows=usable.filter(r=>r.game===id);
      if(!rows.length)continue;
      const names=rows.map(visible);
      lines.push('哈'+id+' · '+rows.length+' 局已复核');
      if(singles)lines.push(ranking(names,false));
      if(pairs)lines.push(ranking(names,true));
    }
    lines.push('仅按可见项目计数，忽略等级，每局同项只算一次。未显示不等于没拿，常见也不代表必选。');
  }
  return lines.join('\n');
}
