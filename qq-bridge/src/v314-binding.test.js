import test from 'node:test';
import assert from 'node:assert/strict';
import {scopedWeapon} from './v311-play.js';
import {acceptsBoundHit} from './v314-binding.js';

const src='hades1/Scripts/TraitData.lua:12-19';
const src2='hades2/Game/Text/zh-CN/TraitText.zh-CN.sjson:128-134';
const request='盾三雷特怎么玩';
const name='【一代】宙斯形态配雷霆乱舞。';
const binding={edition:1,weapons:['盾3'],slots:['雷霆乱舞'],conflict:false};
function accepts(question=request,text=name,changes={}){
  const data={related:true,searched:true,evidence_chars:78,retrieval:'local-synthesis',sources:[src],binding,...changes};
  return acceptsBoundHit({question,scope:scopedWeapon(question),data,text});
}

test('verified unique aspect names and numbers bind equivalently, unlike protagonist names',()=>{
  for(const retrieval of ['reviewed-query','local-synthesis','local-evidence','cards-v5']){
    for(const label of ['盾3','盾三','宙斯盾','宙斯形态'])
      assert.ok(accepts(request,label+'搭配雷霆乱舞。',{retrieval}),label);
    for(const label of ['宙斯','盾30','盾4','盾3和弓3','宙斯形态和喀戎形态'])
      assert.equal(accepts(request,label+'搭配雷霆乱舞。',{retrieval}),false,label);
  }
  const data={binding:{...binding,weapons:['盾1'],slots:[]}};
  assert.equal(accepts('盾1怎么用','扎格列欧斯形态',data),false);
  assert.ok(accepts('盾1怎么用','混沌之盾·扎格列欧斯形态',data));
  assert.equal(accepts(request,name,{retrieval:'local-advice'}),false);
});

test('generated and reviewed replies must bind the original blessing, edition and source',()=>{
  for(const retrieval of ['reviewed-query','local-synthesis','local-advice','local-evidence']){
    for(const changes of [
      {related:false},{searched:false},{evidence_chars:0},{evidence_chars:Infinity},
      {binding:undefined},{binding:{...binding,conflict:true}},{binding:{...binding,weapons:['盾4']}},
      {binding:{...binding,weapons:[]}},{binding:{...binding,slots:[]}},
      {binding:{...binding,slots:['雷霆绝技']}},{binding:{...binding,edition:2}},
      {sources:[]},{sources:['hades1/../bad.lua:42']},{sources:[src,src2]},{sources:[src2]},
      {sources:['hades1/Scripts/TraitData.lua:9-1']}
    ])assert.equal(accepts(request,name,{retrieval,...changes}),false);
    for(const text of ['盾3绕着敌人打','【二代】盾3雷霆乱舞','盾3雷霆绝技'])
      assert.equal(accepts(request,text,{retrieval}),false);
  }
  assert.equal(accepts('盾三怎么玩',name),false,'model added a blessing');
  assert.ok(accepts('宙斯盾配宙斯的特攻',name));
  const boon={binding:{...binding,weapons:[]},retrieval:'local-advice'};
  assert.ok(accepts('哈1雷特怎么用','雷霆乱舞反复击中同一个目标。',boon));
  assert.equal(accepts('哈1雷特怎么用','合理利用海潮冲刺。',boon),false);
});

test('single-card title omissions and old two-edition responses retain their scope',()=>{
  const both='【一代】能反弹。\n【二代】可短暂反弹。';
  const card={retrieval:'cards-v5',binding:undefined,sources:undefined};
  assert.ok(accepts('哈2神圣冲刺',both,card));
  assert.equal(accepts('哈2神圣冲刺',both,{...card,sources:[src]}),false);
  const ambiguous={...card,binding:{edition:0,conflict:true,weapons:[],slots:['神圣冲刺','神圣冲刺']},sources:[src,src2]};
  assert.ok(accepts('神圣冲刺有什么效果',both,ambiguous));
  assert.ok(accepts('一代和二代神圣冲刺有什么区别',both,ambiguous));
  assert.equal(accepts('神圣冲刺有什么效果','【二代】可短暂反弹。',ambiguous),false);
  assert.equal(accepts('神圣冲刺有什么效果',both,{...ambiguous,retrieval:'local-synthesis'}),false);
  assert.ok(accepts('二代神圣冲刺伤害是多少','【二代】普通初始伤害10点。',{
    retrieval:'cards-v5',intent:'number',sources:[src2],binding:{edition:2,weapons:[],slots:['神圣冲刺'],conflict:false}
  }));
});

test('legacy direct sources cannot answer scoped or generated requests',()=>{
  const legacy={retrieval:'source',binding:undefined,sources:undefined};
  assert.ok(accepts('测试','资料',legacy));
  for(const q of ['哈一测试','二代测试','盾3怎么玩','盾3和弓二比较','宙斯形态','雷特','一代和二代区别'])
    assert.equal(accepts(q,'资料',legacy),false,q);
  assert.equal(accepts('测试','【资料综合】资料',legacy),false);
  assert.equal(accepts('测试','资料',{...legacy,binding}),false);
});
