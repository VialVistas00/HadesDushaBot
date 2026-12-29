import test from 'node:test';
import assert from 'node:assert/strict';
import {createFeedback,isVoteEvent} from './v3-feedback.js';

let seq=10;
function ev(text,{user=7,group=42,bot=99,at=true,reply,mid=++seq}={}) {
  const message=[];
  if (reply!=null) message.push({type:'reply',data:{id:reply,text:'ignored'}});
  if (at) message.push({type:'at',data:{qq:String(bot)}});
  message.push({type:'text',data:{text}});
  return {user_id:user,group_id:group,self_id:bot,message_id:mid,message_type:'group',message};
}
function init(options={}) {
  const f=createFeedback(options);
  f.remember({id:'a',event:ev('弓二怎么玩'),replyIds:[101,'102'],answer:'酒特攻',now:100});
  return f;
}

test('requires deliberate target, ignores own and unrelated messages',()=>{
  const f=init();
  for (const x of [ev('错了',{group:2}),ev('错了',{user:99}),ev('答非所问',{bot:88}),ev('错了',{at:false}),ev('谢谢',{user:8}),
    ev('你答错了',{reply:404}),{...ev('答错了'),message_type:'private'},{...ev('不对'),sender:{user_id:'99'}},
    {...ev('答错了'),post_type:'message_sent'},ev('不对',{mid:101}),ev('我搞错了'),ev('没错吧'),ev('我没用过这套'),ev('你没有说错'),ev('这个对不对'),ev('转发你说错了')]) {
    assert.equal(f.observe(x,200),null);
  }
  const x=ev('你答错了');x.message.push({type:'at',data:{qq:50}});
  assert.equal(f.observe(x,200),null);
});

test('quoted replies identify the answer, not the most recent topic',()=>{
  const f=init();
  f.remember({id:'b',event:ev('拳三怎么玩'),replyIds:[103],answer:'示例',now:150});
  assert.equal(f.observe(ev('你说错了'),180),null);
  assert.equal(f.context(ev('那锤子呢'),180),null);
  assert.equal(f.context(ev('那锤子呢',{reply:101}),180),'a');
  const msg=ev('答非所问',{at:false,reply:102,user:8});
  assert.deepEqual(f.observe(msg,190),{id:'a',kind:'negative',reason:'off_topic',confidence:'high'});
  assert.equal(f.observe(msg,200),null);
  assert.equal(f.observe(ev('谢谢',{at:false,reply:101,user:8}),200),null);
  assert.equal(f.observe(ev('谢谢！',{reply:103}),200)?.id,'b');
  assert.equal(f.observe(ev('说反了',{reply:101}),200)?.id,'a');
});

test('same user can clarify without consuming a rating; no user or message data in feedback',()=>{
  const f=init(), msg=ev('那锤子呢？');
  assert.equal(f.context(msg,200),'a');
  assert.deepEqual(f.observe(msg,200),{id:'a',kind:'clarify',reason:'follow_up',confidence:'medium'});
  assert.equal(f.observe(msg,200),null);
  assert.equal(f.observe(ev('不正确'),210)?.kind,'negative');
  assert.equal(f.observe(ev('错了'),220),null);
  assert.equal(f.context(ev('那锤子呢',{at:false,reply:101}),230),null);
  assert.equal(f.context(ev('那锤子呢',{user:8,reply:101}),230),null);
  assert.equal(f.observe(ev('那锤子呢',{user:8,reply:101}),230),null);
  f.remember({id:'b',event:msg,answer:'示例',now:230});
  assert.equal(f.context(ev('那镜子呢'),240),'b');
});

test('TTL and capacity are enforced with empty reply IDs',()=>{
  const f=init({limit:1});
  assert.equal(f.context(ev('为什么'),180100),null);
  assert.equal(f.observe(ev('谢谢',{reply:101}),180100)?.kind,'positive');
  assert.equal(f.observe(ev('谢谢',{user:9,reply:101}),600100),null);
  f.remember({id:'b',event:ev('拳三怎么玩'),answer:'示例',now:600200});
  assert.equal(f.context(ev('为什么'),600201),'b');
  assert.equal(f.observe(ev('我问的是拳四'),600202)?.kind,'clarify');
  f.remember({id:'c',event:ev('举个例子',{user:5}),answer:'示例',now:600203});
  assert.equal(f.context(ev('为什么'),600204),null);
  assert.equal(f.context(ev('为什么',{user:5}),600205),'c');
});
test('ambiguous IDs, malformed events, expired turns and invalid limits fail closed',()=>{
  const f=init({ttlMs:50});
  f.remember({id:'b',event:ev('盾三怎么打'),answer:'示例',replyIds:['101'],now:110});
  assert.equal(f.observe(ev('胡说',{reply:101}),120),null);
  assert.equal(f.observe(ev('胡说',{reply:102}),150),null);
  assert.equal(f.context({},160),null);
  assert.equal(f.observe(null),null);
  assert.throws(()=>createFeedback({limit:0}));
  assert.throws(()=>createFeedback({ttlMs:0}));
});
test('negated corrections and uncertainty do not generate complaints',()=>{
 for(const q of ['你没有瞎编，确实是这样！','我觉得你没有答非所问','这个机制是不是已经过时了？','你是不是答错了？','有人说你说反了','你答非所问了吗？']){
   const f=init();assert.notEqual(f.observe(ev(q,{reply:101}),200)?.kind,'negative',q);
 }
});

function face(id,options={}){
  const msg=ev(' ',options);
  msg.message.push({type:'face',data:{id}});
  return msg;
}
test('v313 directed votes recognize QQ faces, emoji variants and dedicated named commands',()=>{
  const quote={reply:102,at:false};
  for(const [kind,reason,msg] of [
    ['positive','thumbs_up',ev('【大拇指】',quote)],
    ['negative','thumbs_down',ev('【摇食指】',quote)],
    ['negative','thumbs_down',ev('摇食指',quote)],
    ['positive','thumbs_up',ev('大拇指',quote)],
    ['negative','thumbs_down',ev('向下竖大拇指',quote)],
    ['negative','thumbs_down',face(123,quote)],
    ['negative','thumbs_down',ev('【向下竖大拇指】',quote)],
    ['positive','thumbs_up',ev('👍',{reply:'102'})],
    ['positive','thumbs_up',ev(' 👍🏽 ',quote)],
    ['negative','thumbs_down',ev('👎️',quote)],
    ['negative','thumbs_down',ev('👎🏿',quote)],
    ['positive','thumbs_up',face(76,quote)],
    ['negative','thumbs_down',face('77',quote)]
  ]){
    const f=init();
    assert.equal(isVoteEvent(msg),true);
    assert.equal(f.context(msg,200),null);
    assert.deepEqual(f.observe(msg,200),{id:'a',kind,reason,confidence:'high',explicit:true});
    assert.equal(f.observe(msg,201),null);
    assert.equal(isVoteEvent(msg),true);
    assert.equal(f.observe(ev('答错了',{reply:101}),205),null);
    assert.equal(f.observe(face(76,{reply:102}),210),null);
  }
});
test('v313 only named commands can target a unique unquoted turn without @',()=>{
  for(const msg of [ev('【大拇指】',{at:false}),ev('【摇食指】',{at:false}),ev('【向下竖大拇指】',{at:false}),ev('👍'),face(77)]){
    assert.equal(isVoteEvent(msg),true);
    const f=init();
    const signal=f.observe(msg,180099);
    assert.equal(signal.id,'a');
    assert.equal(signal.confidence,'medium');
    assert.equal(signal.explicit,true);
    assert.equal(init().observe(msg,180100),null);
  }
  for(const msg of [ev('👍',{at:false}),ev('👎',{at:false}),face(76,{at:false}),face(123,{at:false}),face(77,{at:false})]){
    assert.equal(isVoteEvent(msg),false);
    assert.equal(init().observe(msg,200),null);
  }
});
test('v313 ambiguous and foreign votes cannot select another user or fall back to a different turn',()=>{
  const f=init();
  f.remember({id:'b',event:ev('炮3'),replyIds:[103],answer:'示例',now:120});
  for(const args of [{at:false},{reply:404},{reply:101,user:8},{reply:101,bot:98},{reply:101,group:43},
    {reply:103,user:8},{reply:103,mid:103}]){
    const msg=ev('【大拇指】',args);
    assert.equal(isVoteEvent(msg),true);
    assert.equal(f.observe(msg,200),null);
  }
  assert.equal(f.observe(ev('👎',{reply:101}),220).id,'a');
  assert.equal(f.observe(face(76,{reply:103}),225).id,'b');
  const g=init();
  g.remember({id:'c',event:ev('杖3',{user:8}),replyIds:[101],answer:'示例',now:120});
  assert.equal(g.observe(ev('👍',{reply:101}),200),null);
  assert.equal(g.observe(ev('👍',{reply:102}),600100),null);
});
test('v313 mixed, quoted text, spoofed face summaries and conflicting signals are not votes',()=>{
  const extra=ev('【大拇指】');
  extra.message.push({type:'at',data:{qq:7}});
  const repeated=face(76);
  repeated.message.push({type:'face',data:{id:77}});
  const unrelated=face(75);
  unrelated.message.at(-1).data.summary='👍';
  const mixed=ev('谢谢');
  mixed.message.push({type:'face',data:{id:77}});
  for(const msg of [extra,repeated,unrelated,mixed,ev('【大拇指】【摇食指】'),ev('【大拇指】【向下竖大拇指】'),ev('👍👎'),
    ev('别人说【大拇指】'),ev('👍 是什么意思？'),ev('【大拇指】？'),ev('[CQ:face,id=76]'),
    ev('大拇指',{at:false}),ev('摇食指',{at:false}),ev('👎',{user:99}),{...ev('👍'),message_type:'private'}]){
    assert.equal(isVoteEvent(msg),false);
    assert.equal(init().observe(msg,200),null);
  }
});
