import {aspects1} from './v3-aspects1.js';
import {aspects2} from './v3-aspects2.js';
import {shorthand,splitAspect} from './v3-aspect-compare.js';
import {scopeQuestion} from './v3-evidence.js';

// Slot priorities are practice suggestions derived from the matching mechanic,
// never claims that a particular hammer is eligible or a build was observed.
const slots={
 剑:['普攻','特攻后接普攻','可嵌入的投弹','结界内的普攻'],
 矛:['往返特攻','冲锋后的投弹','横扫后接普攻','远程特攻'],
 盾:['普攻','冲撞后的特攻','持续命中的特攻','装入盾中的投弹'],
 弓:['蓄力普攻','锁定后的特攻','装入箭中的投弹','特攻标记后的普攻'],
 拳:['连续普攻','拉近后的普攻','攒满后的特攻','冲刺特攻'],
 炮:['连续普攻','吃到爆炸增益后的普攻','手动装填后的普攻','持续普攻'],
 杖:['特技','法阵','Ω攻击','铺场攻击'],
 刀:['背刺普攻','Ω攻击','法阵内追踪的特技','多段攻击'],
 炬:['连续攻击','配合特技引爆的攻击','Ω攻击','Ω特技'],
 斧:['普攻','配合Ω特技的法阵','快速普攻','重击普攻'],
 骷:['普攻','配合特技引爆的攻击','Ω特技','连射攻击'],
 黑:['快速普攻','巫术','奔跑冲撞','弹跳特技']
};
const practice={
 剑:['用短连段从侧面切入，打一轮就走','别把整套连段打在敌人正面'],
 矛:['拉到矛尖距离先试探，等怪落空再出手','别在敌人贴脸时才开始蓄力'],
 盾:['用正面格挡等反击机会，留好侧移空间','举盾时留意侧后方，先把怪引到同一面'],
 弓:['换到直线上逐个点杀，射完横向移动','别为了多蓄一瞬站在敌人弹道上'],
 拳:['从侧后方打短连段，敌人起手就撤','不要在有护甲的怪面前赌硬直'],
 炮:['把特攻落点放在敌人前进路线上','别站着等爆炸，先绕开来袭弹幕'],
 杖:['用法阵限制小怪，再从圈外攻击','别为追跑出法阵的单只小怪冲进怪堆'],
 刀:['用法阵拦住前排，再绕到侧面打短连段','不要在敌群中心打完连段才找退路'],
 炬:['边移动边调整与目标的距离，优先清追兵','别只盯着飞出去的火焰，注意脚下'],
 斧:['先放法阵，等敌人出招结束再挥第一击','没有足够空当时别硬接最后一击'],
 骷:['先用法阵截住追兵，再沿安全路线输出','别直接冲进怪群中心，先看好退出方向'],
 黑:['等敌人打空后从侧面切入，打两下就撤','别沿着敌人远程攻击的直线冲过去']
};
// Supply the actual game and form before the service performs query rewriting.
export function scopedWeapon(question){
 const scope=scopeQuestion(question);
 if(scope.cross)return scope;
 const form=splitAspect(scope.query);
 if(!form)return scope;
 const {id,row,rest}=form,game=aspects1[id]?1:2;
 if(scope.game&&scope.game!==game)return scope;
 // The six first aspects in each game share one protagonist name. The
 // numbered id identifies them uniquely; the name alone does not.
 const prefix=(game===2?'二代':'一代')+id;
 const body=rest.replace(/[一二]代/gu,' ').replace(/\s+/gu,' ').trim();
 const query=[prefix,id.endsWith('1')?'':row.name,body].filter(Boolean).join(' ');
 return {game,id,row,query:query.length<=300?query:scope.query};
}
const detail=/详细|展开|细讲|说具体|具体点|细说|攻略|配装|搭配/;
export function playRequest(question){
 const s=shorthand(question.normalize('NFKC').replace(/\s/g,''));
 const scope=scopeQuestion(s);
 const body=scope.query.replace(/^(?:一代|二代)?(?:请问|请教一下)?/,'').replace(/[()，,。?!！、~]/g,'');
 const match=body.match(/^([剑矛盾弓拳炮杖刀炬斧骷黑][1-4])(?:的)?(?:怎么玩|咋玩|怎么上手|怎么操作|怎么用|玩法|打法|怎么配装|怎么搭配|攻略)(?:呀|啊|呢|一下|请|讲解?|说|能不能|详细|点|一点|些|展开|具体|细讲|细说|攻略|吗)*$/);
 if(!match)return null;
 const id=match[1],game=aspects1[id]?1:2;
 if(scope.game&&scope.game!==game)return null;
 return {id,game,full:detail.test(s),row:(game===1?aspects1:aspects2)[id]};
}

// TraitText.zh-CN.sjson: ApolloWeaponBoon, DemeterCastBoon, HeraManaBoon,
// StaffExAoETrait. TraitData_Staff.lua:492 excludes StaffRaiseDeadAspect.
const momus=[
 '祝福：主打Ω攻击可选阿波罗「光耀打击」扩大打击范围。敌人容易跑开时，用得墨忒尔「冰雪之环」控住小怪。',
 '锤子：主攻线遇到「横竖皆祸」可以拿，Ω攻击会向四个方向打。让怪沿十字线靠近，别追着怪蓄力。',
 '循环：在怪群前方放法阵，沿怪走来的方向蓄Ω攻击，侧移躲招，再补Ω特技。首领冲刺时先躲，等它停下再铺。',
 '替代：没拿到锤子就把怪引成一列。缺魔可选赫拉「祖荫汇流」，耗尽时会预留部分魔力来回满，本房间可用上限会变低。',
 '误区：同类Ω连按会覆盖旧位置。只要敌人还在范围里，就让上一轮打完，换另一种Ω或走位。'
];
export function playAnswer({id,game,full,row}){
 const slot=slots[id[0]][Number(id[1])-1];
 const [other,mistake]=practice[id[0]];
 const lines=['【'+(game===1?'一':'二')+'代】'+id+' · '+row.weapon+' · '+row.name,'机制：'+row.mechanic];
 if(!full)lines.push('操作建议：'+row.tip);
 else if(id==='杖3')lines.push(...momus);
 else lines.push('祝福：先围绕'+slot+'选增伤，先试一间看能否稳定命中。',
  '锤子：对照说明看能否强化这轮的出手或覆盖范围。具体锤名和兼容性还没核实。',
  '循环：'+row.tip,'替代：没拿到主力增伤，'+other+'。',
  '误区：'+mistake+'。');
 const answer=lines.join('\n');
 return {answer,tag:id,intent:'aspect',related:true,evidence:{game,weapon:id,grounded:true,chars:answer.length,retrieval:'aspect-reference',sources:row.refs}};
}
