import test from 'node:test';
import assert from 'node:assert/strict';
import {createFeedback} from './v3-feedback.js';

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
