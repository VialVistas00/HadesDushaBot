import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';

// Data stays in the original source blocks. In particular, do not merge two
// screenshots' boons, treat examples as mandatory, or invent mirror settings.
export function present({question,intent,selected,alternative,sourceOnly=false}){
  const answer=selected.answer;
  if(sourceOnly||!/怎么玩|怎么打|打法|如何打|怎么配|怎么过|怎么用|怎么练|怎么上手|操作|拿什么|优先选/.test(question))return answer;
  if(/群文件|攻略|历史版本|旧版|对比|区别|还是|只看|统计|截图|名人堂|战绩|最多|常见|最高|最低|几局|镜子|契约|誓约|面板|技能效果|解锁|锤子|互斥|冲突|神力模式/.test(question))return answer;
  const {game,weapon,level}=intent;
  const aspect=(game===1?aspects1:game===2?aspects2:{})[weapon];
  const scope=level!=null?level+(game===2?'恐惧':'热'):'';
  if(selected.source==='runs'&&scope&&answer.includes('匹配 ')){
    if(!aspect){
      if(weapon)return answer;
      return answer+'\n你打算用哪把武器、哪个形态？我可以按这档难度继续筛。';
    }
    const lines=answer.split('\n');
    const titles=[];
    for(const [n,l] of lines.entries())if(/^(?:(?:名人堂|自动识别，未复核) · )?哈[12] · /.test(l))titles.push(n);
    if(!titles.length||!lines[titles[0]].includes(weapon))return answer;
    const example=lines.slice(titles[0],titles[1]||lines.length);
    const lead=weapon+' · '+scope+' 操作建议：'+aspect.tip;
    const parts=[lead,lines[0]+'，举一局：',...example];
    if(!example.some(t=>/^祝福\/强化/.test(t)))parts.push('这局没有辨清祝福，不能反推完整配装。');
    if(alternative?.safe&&alternative.source==='guides'&&
      /怎么配|拿什么|优先选/.test(question)&&alternative.answer.includes(weapon)&&!alternative.answer.includes('旧版本')){
      const tip=alternative.answer.split('\n').find(t=>t.length>=10&&t.length<=85&&
        !/没有相同难度|血分配|游戏流程|别的武器|^群攻略/.test(t)&&/优先|开局|出门|推荐|适合|常用/.test(t));
      if(tip)parts.push('通用攻略另建议（不代表这局）：'+tip);
    }
    return parts.join('\n');
  }
  if(!aspect||!['guides','experience'].includes(selected.source)||/群友|大家|群里/.test(question))return answer;
  if(game===2&&selected.source==='experience'&&/怎么玩|怎么用|怎么配|操作|怎么练/.test(question)){
    const lines=answer.split('\n');
    const one=lines.slice(1).find(x=>x.includes(weapon));
    return [weapon+' · '+aspect.name+'：'+aspect.mechanic,'操作建议：'+aspect.tip,...(one?[lines[0],one]:[])].join('\n');
  }
  if(selected.source==='guides'&&/玩法|怎么玩|操作|怎么打|怎么用/.test(question)&&answer.length<=400&&!/旧版本|先.{1,22}再|操作建议|出手顺序/.test(answer)){
    return weapon+' · '+aspect.name+'操作建议：'+aspect.tip+'\n'+answer;
  }
  return answer;
}
