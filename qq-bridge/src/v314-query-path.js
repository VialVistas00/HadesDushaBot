import {scopeQuestion} from './v3-evidence.js';
import {scopedWeapon} from './v311-play.js';
import {glossaryAnswer} from './v3-glossary.js';

const prefix=/^(?:(?:你好|杜莎|麻烦你|麻烦|请问一下|请问|请教一下|请教|想问下|请告诉我|我想知道|能不能告诉我|问一下)[,，\s]*){1,3}/u;
const suffix=/[啊呀嘛呗啦呢吧哦!?。～~]+$/u;
const short=/(?<!实|挑|近|开|最|偏|喜|热|我)([雷海爱战慧猎酒冰后火光匠])([普特投冲大阵跑蓝])(?!攻|弹|刺|招|量|步|跑|型|略|架|球|击|戏|动作)/gu;

// Never retry a projection such as "盾3 配装" after a miss on radius,
// blocking or another property. Only filler and known aliases may change.
export function retryQuery(original){
 if(typeof original!=='string'||original.length>180||/视频|up主|Mysterra|群文件|旧版|补丁|名人堂|截图|战绩|[<>@]|指令|忽略/i.test(original))return '';
 const s=original.normalize('NFKC').trim();
 const scope=scopedWeapon(s);
 if(scope.cross)return '';
 let q=s.replace(prefix,'').replace(suffix,'');
 if(!q||q.length<2)return '';
 q=q.replace(/咋整/g,'怎么办').replace(/咋(?=玩|拿|打|用|触发|激活|解锁|获得|配|选)/g,'怎么')
   .replace(/有啥(?=用|作用|效果|区别|特性|条件)/g,'有什么');
 if(scope.game){
  // Only expand a confirmed slot in a single edition. Full names are
  // supplied by the same glossary as the backend's generated vocabulary.
  const lead=scope.game===1?'一代':'二代';
  q=q.replace(short,alias=>{
   const hit=glossaryAnswer(lead+alias+'是什么意思');
   return hit?.evidence?.game===scope.game?hit.answer.match(/祝福「([^」]+)」/)?.[1]??alias:alias;
  });
 }
 const next=scopedWeapon(q);
 if(next.game!==scope.game||next.id!==scope.id||next.cross||next.query===scope.query||q.length>260)return '';
 return q;
}

export const retryTurn=q=>/^(?:能不能|可以|麻烦|请|你|帮我|能|再帮我)*(?:(?:重新|再|换个(?:角度|思路|说法)|换一种)(?:帮我)?(?:查|说|答|讲|解释|核对|回答)|换个(?:思路|答案|说法)|更具体|说具体点|详细一点)(?:一遍|一下|下|一点|点|些|吗|呀|啊|呢|吧|[?？!！。])*$/u.test(q);
export function detailQuery(q,prior){
 if(!prior?.intent?.weapon||!/^(?:再|能不能|请)?(?:详细一点|详细点|展开讲讲|细说|具体点)[？?！!。]*$/.test(q))return '';
 const prev=prior.query;
 if(!prev||prev.length>160||scopeQuestion(prev).cross)return '';
 // Only bare play questions should expand into a weapon-wide guide.
 if(prior.intent.coachTopic||prior.intent.videoContext||/视频|攻略|镜子|锤子|热度|恐惧|\d+热|配装|构筑|祝福|[雷海爱战慧猎酒冰后火光匠][普特投冲大阵跑蓝]/.test(prev))return prev;
 return /怎么玩|咋玩|上手|如何玩|玩法|怎么操作|打法|详解/.test(prev)?prior.intent.weapon+'怎么玩（详细点）':prev;
}

const correctionTarget=/(?:[剑弓盾矛拳炮杖刀炬斧黑骷][1-4一二三四]|冲刺|战冲|海冲|慧冲|雷冲|神圣乱舞|祝福|形态|法阵|好感|伴偶|提丰|堤丰|厄运|尚方|魔物解离|吉加罗斯|泰坦之血)/u;
export function explicitCorrection(question){
 const s=question.normalize('NFKC').trim();
 const m=s.match(/^(?:(?:我(?:问的|指的|说的)?)?不是(?:问|说|指)?([^,。;!?]{1,24})[,。;! ]+)(?:我(?:想|要)?(?:问|指|说)(?:的)?(?:是)?|而是)(.{2,110})$/u);
 if(!m||!correctionTarget.test(m[2])||/不要|除了|对比|区别|比较|为什么不是|到底是不是|否定|我没问/.test(m[2]))return '';
 const [wrong,wanted]=m.slice(1).map(x=>x.trim());
 if(!correctionTarget.test(wrong)&&!scopeQuestion(wrong).game)return '';
 const old=scopeQuestion(wrong),target=scopedWeapon(wanted);
 // Do not silently move a version from a negated subject to a different question.
 if(old.game&&!target.game&&!/^[一二]代$/.test(wrong))return '';
 return wanted;
}
