import test from 'node:test';
import assert from 'node:assert/strict';
import {bindPendingDelivery} from './v312-delivery.js';
import {withFeedbackFooter, FEEDBACK_FOOTER} from './v313-footer.js';

const base={user:'11',self:'99',answer:'盾三先放特攻，再绕到敌人另一侧。'};
function create(){
  const calls=[],segments=[];
  const state={enabled:true,account:'99',ignored:false,now:0,version:1,chain:Promise.resolve()};
  let delivery;
  const pending={group:'42',bind:api=>{delivery=api}};
  const bot={
    isConnected:true,socket:{},
    async getLoginInfo(){calls.push('login');return {user_id:99}},
    async getGroupMemberInfo(group,user,opt){
      calls.push('member');
      assert.deepEqual([group,user,opt.noCache],[42,11,true]);
      return {user_id:user,group_id:group};
    },
    async sendGroupMessage(group,msg,opt){
      calls.push('send');
      assert.equal(group,42);
      assert.equal(opt.timeoutMs,15000);
      segments.push(msg);
      return {message_id:-10};
    }
  };
  bindPendingDelivery({
    pending,bot,selfId:()=>state.account,allowed:key=>key==='group:42'&&state.enabled,
    ignored:()=>state.ignored,hasToken:text=>text.includes('SECRET-FAKE'),escapeText:s=>s,
    guard:(key,opt)=>{
      assert.equal(key,'group:42');
      assert.equal(opt.ai,true);
      const version=state.version;
      return ()=>{if(version!==state.version)throw Error('revoked')};
    },
    sendChainFor:()=>state.chain,
    rememberSendChain:(key,chain)=>{assert.equal(key,'group:42');return state.chain=chain},
    delay:async()=>{calls.push('delay')},timeoutMs:15000,now:()=>state.now
  });
  const send=(job={})=>delivery.send({...base,commit:()=>{calls.push('commit');return true},...job});
  return {send,ready:delivery.ready,pending,bot,state,calls,segments};
}

test('delivery never accepts a model-supplied mention, QQ action, token, unsafe target or extra destination',async()=>{
  const h=create();
  for(const user of ['all','-1','0',0,'',null,' 11','11.2','99','9999999999999999999',{qq:'11'}])
    assert.equal(await h.send({user}),'cancel');
  for(const answer of ['','  ','@all','＠全体成员','[CQ:at,qq=all]','[ＣＱ：image]','SECRET-FAKE','加我微信号：someone','abc\0','甲'.repeat(1001)])
    assert.equal(await h.send({answer}),'cancel');
  assert.equal(await h.send({self:undefined}),'cancel');
  assert.equal(await h.send({self:'98'}),'defer');
  h.state.ignored=true;
  assert.equal(await h.send(),'cancel');
  assert.deepEqual(h.calls,[]);
  h.state.ignored=false;
  assert.equal(await h.send({group:'43',atUserId:'44'}),'sent');
  assert.deepEqual(h.calls,['login','member','commit','send','delay']);
  assert.deepEqual(h.segments,[[{type:'at',data:{qq:'11'}},{type:'text',data:{text:' '+withFeedbackFooter(base.answer)}}]]);
});

test('account, socket, group and member mismatches do not consume the send claim',async()=>{
  for(const change of [
    h=>h.bot.getLoginInfo=async()=>({user_id:98}),
    h=>h.bot.getGroupMemberInfo=async()=>({user_id:11,group_id:47}),
    h=>h.bot.getGroupMemberInfo=async()=>({user_id:10,group_id:42}),
    h=>h.bot.getGroupMemberInfo=async()=>{throw Error('offline')},
    h=>h.bot.getGroupMemberInfo=async()=>{h.bot.socket={};return {user_id:11,group_id:42}},
    h=>h.pending.group='47',h=>h.bot.isConnected=false
  ]){
    const h=create();change(h);
    assert.equal(await h.send(),'defer');
    assert.ok(!h.calls.includes('commit')&&!h.calls.includes('send'));
  }
});

test('recheck policy, expiry, account and concurrent revocation at the front of the per-group queue',async()=>{
  for(const change of [
    h=>h.state.version++,h=>h.state.account='100',h=>h.state.enabled=false,
    h=>h.state.ignored=true,h=>h.state.now+=30001,h=>h.bot.socket={}
  ]){
    const h=create();
    const wait=Promise.withResolvers();
    h.state.chain=wait.promise;
    const done=h.send();
    await new Promise(resolve=>setImmediate(resolve));
    assert.deepEqual(h.calls,['login','member']);
    change(h);
    wait.resolve();
    assert.ok(['defer','cancel'].includes(await done));
    assert.deepEqual(h.calls,['login','member']);
  }
});

test('an atomic claim suppresses duplicates, revoked claims and expired jobs',async()=>{
  const h=create();
  let live=true;
  const claim={commit:()=>{if(!live)return false;live=false;return true}};
  assert.deepEqual(await Promise.all([h.send(claim),h.send(claim)]),['sent','defer']);
  assert.equal(await h.send({commit:()=>{throw Error('write failure')}}),'defer');
  assert.equal(h.segments.length,1);
});

test('uncertain receipts are never retried by transport and never poison subsequent sends',async()=>{
  for(const ack of [null,{}, {message_id:0}, {message_id:'not valid'}, Error('timeout')]){
    const h=create();
    const send=h.bot.sendGroupMessage;
    h.bot.sendGroupMessage=async()=>{h.calls.push('send');if(ack instanceof Error)throw ack;return ack};
    assert.equal(await h.send({onSent:()=>h.calls.push('feedback')}),'uncertain');
    assert.deepEqual(h.calls,['login','member','commit','send','delay']);
    h.bot.sendGroupMessage=send;
    assert.equal(await h.send(),'sent');
  }
});

test('only confirmed deliveries register feedback and duplicate footers are collapsed',async()=>{
  const h=create(),ids=[];
  assert.equal(await h.send({answer:withFeedbackFooter(base.answer),onSent:ack=>ids.push(ack)}),'sent');
  assert.equal(h.segments[0][1].data.text,' '+base.answer+'\n\n'+FEEDBACK_FOOTER);
  assert.deepEqual(ids,[[-10]]);
  assert.equal(await h.send({answer:FEEDBACK_FOOTER}),'cancel');
  assert.equal(await h.send({onSent:()=>{throw Error('feedback unavailable')}}),'sent');
  assert.equal(await h.send({onSent:async()=>{throw Error('feedback unavailable')}}),'sent');
  assert.equal(h.segments.length,3);
});
