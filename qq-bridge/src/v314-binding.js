import {splitAspect} from './v3-aspect-compare.js';
import {glossaryAnswer} from './v3-glossary.js';
import {scopeQuestion} from './v3-evidence.js';

// Resolve slots from the same reviewed glossary as the Python index. Never
// let a rewrite add a blessing to a question about a weapon alone.
const slots=[null,new Map(),new Map()];
const gods={雷:'雷神',海:'海神',爱:'爱神',战:'战神',慧:'慧神',猎:'猎神',酒:'酒神',冰:'冰神',后:'天后',火:'火神',光:'光神',匠:'匠神'};
const actions={普:'普攻',特:'特攻',冲:'冲刺',投:'投弹',蓝:'回蓝',阵:'法阵',跑:'奔跑',大:'援助'};
for(const game of [1,2]){
  const table=slots[game];
  for(const [god,title] of Object.entries(gods))for(const slot of game===1?'普特投冲大':'普特阵跑蓝'){
    const short=god+slot;
    const hit=glossaryAnswer((game===1?'一代':'二代')+short+'是什么意思');
    const m=hit?.answer.match(/指(.+?)的(.+?)祝福「(.+?)」/u);
    if(!m||hit.evidence.game!==game)continue;
    const [,deity,action,name]=m;
    for(const alias of [short,god+actions[slot],name])table.set(alias,name);
    for(const who of [deity,title])for(const what of [action,actions[slot]]){
      table.set(who+what,name);
      table.set(who+'的'+what,name);
    }
  }
}
// Athena also has this named boon in II, outside the five main slots.
for(const n of ['神圣冲刺','慧冲','雅典娜冲刺','雅典娜的冲刺'])slots[2].set(n,'神圣冲刺');
slots[2].set('杀阵射击','杀阵射击');

function requestedSlots(question,edition){
  const q=question.normalize('NFKC').replace(/\s+/gu,'')
    .replace(/(?:实战|挑战|近战|开战|战斗|我爱|最爱|喜爱|热爱|偏爱|爱上|喜欢)的?/gu,' ');
  const result=new Set();
  for(const game of edition?[edition]:[1,2]){
    for(const [alias,name] of slots[game])if(q.includes(alias))result.add(name);
  }
  return result;
}

function sourceEditions(sources){
  if(!Array.isArray(sources)||!sources.length)return null;
  const games=new Set();
  for(const ref of sources){
    if(typeof ref!=='string')return null;
    const match=ref.match(/^hades([12])\/(?:Scripts|Game)\/(?:[\w-]+\/)*[\w.-]+\.(?:lua|sjson):([1-9]\d*)(?:-([1-9]\d*))?$/);
    if(!match||Number(match[3])<Number(match[2]))return null;
    games.add(Number(match[1]));
  }
  return games;
}

export function acceptsBoundHit({question,scope,data,text}){
  if(!data||!scope||typeof question!=='string'||typeof text!=='string'||!text.trim()||
     data.related!==true||data.searched!==true||!Number.isSafeInteger(data.evidence_chars)||data.evidence_chars<=0)return false;
  const {binding:b,retrieval:kind,sources}=data;
  const card=kind==='cards-v5';
  // The legacy direct-source endpoint cannot disambiguate an edition,
  // form or boon. It is only usable for a basic unscoped question.
  if(kind==='source')return b===undefined&&!scope.id&&!scope.game&&!scope.cross&&
    !/(?:形态|[剑盾弓拳炮矛杖斧刀炬黑骷]\s*[一二三四1-4])/.test(question)&&
    !requestedSlots(question,0).size&&!/【(?:实战建议|资料综合)】/.test(text);
  // Old official card responses can omit the binding and source list.
  // constrainAnswer in the caller still selects the requested edition.
  if(card&&b===undefined)return !scope.game||!Array.isArray(sources)||
    !sources.some(ref=>String(ref).replaceAll('\\','/').includes('hades'+(3-scope.game)+'/'));
  if(!card&&!['reviewed-query','local-advice','local-synthesis','local-evidence'].includes(kind))return false;
  if(!b||![0,1,2].includes(b.edition)||typeof b.conflict!=='boolean'||
     !Array.isArray(b.weapons)||!Array.isArray(b.slots)||b.weapons.some(w=>typeof w!=='string')||
     b.slots.some(s=>typeof s!=='string'||!s))return false;
  const games=sourceEditions(sources);
  if(!games||scope.game&&b.edition!==scope.game)return false;
  if(scope.id?(b.weapons.length!==1||b.weapons[0]!==scope.id):b.weapons.length!==0)return false;
  const dual=card&&!scope.id&&!scope.game&&!b.edition&&games.size===2&&text.includes('【一代】')&&text.includes('【二代】');
  if(!dual&&(b.conflict||scope.cross||games.size!==1))return false;
  const edition=dual?0:b.edition||[...games][0];
  const answerScope=scopeQuestion(text);
  if(edition&&(!games.has(edition)||answerScope.cross||answerScope.game&&answerScope.game!==edition))return false;
  const targets=requestedSlots(question,edition);
  if(targets.size!==new Set(b.slots).size||!b.slots.every(slot=>targets.has(slot)))return false;
  // Official single-subject numeric/condition cards may omit the title.
  // Model output must actually name the weapon and each requested slot.
  if(card&&!scope.id)return true;
  if(kind==='local-advice'&&scope.id)return false;
  if(scope.id){
    const id=splitAspect(text)?.id;
    const condition=card&&['unlock','cost'].includes(data.intent)&&text.includes(scope.row.weapon);
    if(id!==scope.id&&!(condition&&(!id||data.card_subject===scope.id)))return false;
  }
  return b.slots.every(slot=>text.includes(slot));
}
