// Offline integration harness. Compile only explicitly selected functions from
// known bridge source files. No startup, settings, state, credentials or I/O.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {splitForQQ} from '../src/md-to-plain.js';
import {createReviewer} from '../src/v3-review.js';
import {bindPendingDelivery} from '../src/v312-delivery.js';
import {isVoteEvent} from '../src/v3-feedback.js';
import {FEEDBACK_FOOTER,splitFeedbackAnswer,withFeedbackFooter} from '../src/v313-footer.js';

const staged=new URL('../state/revision/bridge.js',import.meta.url);
const published=new URL('../src/bridge.js',import.meta.url);
const src=fs.readFileSync(fs.existsSync(staged)?staged:published,'utf8').replaceAll('\r\n','\n');
function block(start,end,keep=false) {
  const i=src.indexOf(start);
  assert.ok(i>=0,'missing bridge marker: '+start);
  const j=src.indexOf(end,i+start.length);
  assert.ok(j>i,'missing bridge end: '+end);
  return src.slice(i,j+(keep?end.length:0));
}
function fn(name,indent='  '){
  return block('\n'+indent+'function '+name+'(', '\n'+indent+'}',true);
}
const snippets=[
  fn('allowed',''),fn('ignoredSender',''),fn('escapeCqText',''),
  fn('modeAllowed'),fn('isSessionAllowedInCurrentMode'),fn('sessionPolicy'),
  fn('captureSendGuard'),fn('shouldBlockSilentReply'),fn('hadesQuery'),
  fn('handleRecallNotice'),
  block('  const sendChains = new Map();','  function rememberSendChain('),
  fn('rememberSendChain'),fn('redactKnownTokensOnly'),fn('sendToQQ'),
  block('  function bindHadesDelivery() {','  bot.onPrivateMessage(async (event) => {'),
  block('  async function handleIncoming(kind, id, event, cfg) {',
        '    const resolveAtName = async (qq) => {')+'\n  }',
  block('  bot.onPrivateMessage(async (event) => {','  bot.onGroupMessage(async (event) => {'),
  block('  bot.onGroupMessage(async (event) => {',"  bot.onNotice(")
].join('\n');
assert.match(snippets,/review\.reply\(/,'requires the V3 bridge patch');
assert.ok(snippets.length<24000);
assert.doesNotMatch(snippets,/\b(?:fetch|eval|require|process|import|main|execFile|loadConfig|readFileSync)\s*[.(]/);
const program=new vm.Script(snippets+'\n;({sendToQQ,hadesQuery,sendChains,handleRecallNotice})',{filename:'bridge-offline-fragments.js'});
const at={type:'at',data:{qq:'99'}};
const text=s=>({type:'text',data:{text:s}});
const quote=id=>({type:'reply',data:{id}});
const event=(id=1,changes={})=>({message_type:'group',group_id:42,self_id:99,user_id:11,message_id:id,
  message:[at,text('盾三怎么玩')],...changes});
const initial='群攻略 · 哈1 盾3\n先扔出飞盾，再绕着敌人走位，让特攻持续命中。';
function harness(options={}) {
  const ctx={cfg:{socialV2:{enabled:true},ownerQQ:'17',allow:{groups:[42,47],private:[17,18]},deny:{},ignore:{sendQQ:[]},sendDelayMs:0},
    currentMode:'reserved2',socialV2:{paused:false,conversations:new Map()},state:{sessions:{'group:42':'first'}},
    onebotHealth:{connected:true},selfUserId:'99',bindPendingDelivery,canonicalV2Key:k=>k,
    modePreset:()=>'',convKey:(kind,id)=>kind+':'+id,readRoleState:()=>({mode:mode.value}),
    withTimeout:p=>Promise.resolve(p),sleep:async()=>{},SEND_TIMEOUT_MS:1,
    lastSendFailed:new Map(),KNOWN_AGENT_TOKENS:['SECRET-FAKE'],hasKnownTokenFragment:()=>false,
    splitForQQ,splitFeedbackAnswer,isVoteEvent,text,log:(...args)=>logs.push(args[0]),
    askLocalHades:async q=>{trace.push('legacy');return 'legacy '+q}};
  const trace=[],records=[],observed=[],sent=[],receipts=[],logs=[],links=[],mode={value:'active'};
  const bot=ctx.bot={
    isConnected:true,socket:{},getLoginInfo:async()=>({user_id:99}),
    getGroupMemberInfo:async(group_id,user_id)=>({group_id,user_id}),
    onGroupMessage:handler=>{bot.group=handler},
    onPrivateMessage:handler=>{bot.private=handler},
    async sendGroupMessage(id,msg){
      trace.push('group');
      sent.push({id,msg:Array.isArray(msg)?msg:msg.data.text});
      const index=sent.length;
      if(options.deliver)return options.deliver(index,ctx);
      return {message_id:100+index};
    },
    async sendPrivateMessage(id,msg){trace.push('private');sent.push({id,msg:msg.data.text})}
  };
  const reviewer=createReviewer({group:42,clock:()=>1_000_000,schedule:false,lookup:()=>null,
    ask:async()=>({related:true,answer:initial,evidence:{grounded:true,chars:10}}),
    ledger:{preference:()=>null,feedback:signal=>links.push(signal),record:r=>records.push(r)}});
  const review={
    pending:options.pending,
    valid:reviewer.valid,
    observe(e){trace.push('observe');observed.push(e.message_id);return reviewer.observe(e)},
    async reply(args){
      trace.push('decide');
      const send=async s=>{
        const r=await args.send(s);
        receipts.push({ok:r.ok,replyIds:[...(r.replyIds||[])]});
        trace.push('receipt');
        if(options.after)options.after();
        return r;
      };
      if(options.reply)return options.reply({...args,send},ctx);
      return reviewer.reply({...args,send});
    }
  };
  ctx.hadesLearner=Object.assign(async e=>{
    trace.push('learn');
    if(options.learn)return options.learn(e,ctx);
    return Number(e.group_id)===42?initial:null;
  },{review});
  const api=program.runInNewContext(ctx,{timeout:1000,contextCodeGeneration:{strings:false,wasm:false}});
  return {ctx,bot,mode,trace,sent,observed,records,receipts,links,logs,api};
}

test('group event traverses observer, V3 decision, actual send queue and message receipt',async()=>{
  const h=harness();
  await h.bot.group(event());
  assert.deepEqual(h.trace,['observe','learn','decide','group','receipt']);
  assert.deepEqual(h.receipts,[{ok:true,replyIds:[101]}]);
  assert.deepEqual(h.sent,[{id:42,msg:initial+'\n\n'+FEEDBACK_FOOTER}]);
  assert.equal(h.records[0].status,'sent');
  assert.equal(h.records[0].source,'guides');
  assert.equal(h.api.sendChains.size,0);
  await h.bot.group(event(2,{message:[quote(101),text('答错了')]}));
  assert.equal(h.links.length,1);
  assert.equal(h.links[0].id,h.records[0].id);
  assert.equal(h.links[0].kind,'negative');
  assert.equal(h.links[0].confidence,'high');
  assert.equal(h.sent.length,1);
});

test('send rejection is not logged as delivered or eligible for quoted feedback',async()=>{
  const h=harness({deliver:async()=>{throw Error('synthetic transport failure')}});
  await h.bot.group(event());
  assert.deepEqual(h.receipts,[{ok:false,replyIds:[]}]);
  assert.equal(h.records[0].status,'failed');
  await h.bot.group(event(2,{message:[quote(101),text('答错了')]}));
  assert.deepEqual(h.links,[]);
  assert.ok(h.logs.some(line=>line.includes('发送失败')));
});

test('ordinary messages still reach observation; only explicit target @ with plain text can wake V3',async()=>{
  const h=harness();
  for(const [index,message] of [[text('盾三怎么玩')],[quote(10),text('盾三怎么玩')],
    [{type:'at',data:{qq:18}},text('盾三怎么玩')],[at,text('/status')],
    [at,{type:'image',data:{}},text('盾三怎么玩')],[at,text('长'.repeat(301))],[at,text('  ')]].entries())
    await h.bot.group(event(index+1,{message}));
  assert.equal(h.observed.length,7);
  assert.equal(h.sent.length,0);
  assert.equal(h.trace.includes('decide'),false);
  assert.equal(h.api.hadesQuery('group',event(8,{message:[quote(101),at,text(' 盾'),text('三 ')]}),false),'盾三');
});

test('other authorized group and owner private message keep legacy routing, without V3 state',async()=>{
  const h=harness();
  await h.bot.group(event(1,{group_id:47}));
  for(const user_id of [18,17]){
    await h.bot.private({self_id:99,user_id,message:[text('盾三怎么玩')],message_type:'private'});
  }
  assert.deepEqual(h.sent.map(x=>x.id),[47,17]);
  assert.ok(h.sent.every(x=>x.msg.endsWith(FEEDBACK_FOOTER)));
  assert.equal(h.trace.filter(x=>x==='legacy').length,2);
  assert.deepEqual(h.records,[]);
  assert.deepEqual(h.observed,[]);
});

test('explicit readout rechecks permission after local analysis and never reaches the text reviewer',async()=>{
  const h=harness(),e=event(109,{message:[at,text('识别配置'),{type:'image',data:{}}]});
  const notes=[];
  h.ctx.hadesLearner.review.noteDelivery=note=>notes.push([note.event.message_id,Array.from(note.replyIds),note.kind]);
  h.ctx.hadesLearner.imageReply=()=>Promise.resolve('图标可见的部分，背刺+50%');
  await h.bot.group(e);
  assert.equal(h.sent.length,1);
  assert.equal(h.sent[0].msg,withFeedbackFooter('图标可见的部分，背刺+50%'));
  assert.equal(h.records.length,0);
  h.ctx.hadesLearner.imageReply=async()=>{h.ctx.socialV2.paused=true;return '不应发送'};
  await h.bot.group({...e,message_id:110});
  assert.equal(h.sent.length,1);
  assert.deepEqual(notes,[[109,[101],'image']]);
});

test('self echoes, ignored senders, whitelist, pause, disable and silent mode precede observation',async()=>{
  const h=harness();
  await h.bot.group(event(1,{user_id:'99'}));
  await h.bot.group(event(2,{sender:{user_id:'99'}}));
  await h.bot.group(event(3,{group_id:49}));
  await h.bot.private({self_id:99,user_id:99,message:[text('self')]});
  h.ctx.cfg.ignore.sendQQ=['11'];await h.bot.group(event(4));
  h.ctx.cfg.ignore.sendQQ=[];h.ctx.socialV2.paused=true;await h.bot.group(event(5));
  h.ctx.socialV2.paused=false;h.ctx.cfg.socialV2.enabled=false;await h.bot.group(event(6));
  h.ctx.cfg.socialV2.enabled=true;h.mode.value='silent';await h.bot.group(event(7));
  assert.deepEqual(h.trace,[]);
});

test('revoking group or sender permission while deciding prevents delivery',async()=>{
  for(const revoke of [ctx=>{ctx.cfg.deny.group=[42]},ctx=>{ctx.cfg.ignore.sendQQ=['11']},
    ctx=>{ctx.socialV2.paused=true},ctx=>{ctx.currentMode='chat'},ctx=>{ctx.cfg.socialV2.enabled=false}]){
    const h=harness({reply:async({send,allowed},ctx)=>{revoke(ctx);assert.equal(allowed(),false);await send(initial)}});
    await h.bot.group(event());
    assert.deepEqual(h.sent,[]);
    assert.deepEqual(h.receipts,[{ok:false,replyIds:[]}]);
  }
});

test('real text splitter preserves surrogate pairs, CQ escaping, redaction and per-part receipt IDs',async()=>{
  const long='甲'.repeat(3999)+'🐍'+ '乙'.repeat(3999)+'[CQ:at,qq=all] SECRET-FAKE';
  const h=harness({reply:async({send})=>send(long)});
  await h.bot.group(event());
  assert.deepEqual(h.receipts,[{ok:true,replyIds:[101,102,103]}]);
  assert.equal(h.sent.map(x=>x.msg).join(''),withFeedbackFooter(long.replace('[CQ:','[CQ：').replace('SECRET-FAKE','***')));
  assert.ok(h.sent.every(x=>x.msg.isWellFormed()&&x.msg.length<=4000));
});

test('partial failure and revocation during queued parts both yield failed batch receipts',async()=>{
  for(const fail of ['transport','deny','session','paused','mode']){
    const h=harness({reply:async({send})=>send('甲'.repeat(4010)),deliver:async(n,ctx)=>{
      if(n===1){
        if(fail==='deny')ctx.cfg.deny.groups=[42];
        if(fail==='session')ctx.state.sessions['group:42']='new';
        if(fail==='paused')ctx.socialV2.paused=true;
        if(fail==='mode')ctx.currentMode='chat';
      }else throw Error('synthetic failure on second part');
      return {message_id:701};
    }});
    await h.bot.group(event());
    assert.deepEqual(h.receipts,[{ok:false,replyIds:[701]}]);
    assert.equal(h.sent.length,fail==='transport'?2:1);
  }
});

test('concurrent redelivery of an event is idempotent and post-delivery exceptions cannot trigger legacy fallback',async()=>{
  const h=harness();
  await Promise.all([h.bot.group(event()),h.bot.group(event())]);
  assert.equal(h.sent.length,1);
  assert.equal(h.records.length,1);
  const crashed=harness({after(){throw Error('after send')}});
  await crashed.bot.group(event());
  assert.equal(crashed.sent.length,1);
  assert.equal(crashed.trace.includes('legacy'),false);
});

test('reentrant different messages retain per-turn receipt state in a shared send chain',async()=>{
  const h=harness({deliver:async n=>{if(n===1)throw Error('first request');return {message_id:900+n}}});
  await Promise.all([h.bot.group(event(1)),h.bot.group(event(2))]);
  assert.deepEqual(h.receipts,[{ok:false,replyIds:[]},{ok:true,replyIds:[902]}]);
  assert.deepEqual(h.records.map(r=>r.status),['failed','sent']);
  assert.equal(h.api.sendChains.size,0);
});

test('malformed sender and bot events cannot fall through to legacy send',async()=>{
  const h=harness();
  for(const [n,fields] of [
    {sender:{is_bot:true}},{sender:{role:'bot'}},{is_self:true},{sender:{user_id:12}},
    {user_id:undefined},{self_id:null},{message_type:'private'},{post_type:'notice'}
  ].entries())await h.bot.group(event(n+1,fields));
  assert.deepEqual(h.trace,[]);
  assert.deepEqual(h.sent,[]);
  assert.deepEqual(h.records,[]);
  await h.bot.group(event(11,{sender:{user_id:'11'},post_type:'message'}));
  assert.equal(h.sent.length,1,'legitimate numeric ID aliases must still correlate');
});

test('OneBot success without an ID is delivered but arbitrary quotes cannot attach to it',async()=>{
  for(const result of [undefined,{}, {message_id:null}]){
    const h=harness({deliver:async()=>result});
    await h.bot.group(event());
    assert.deepEqual(h.receipts,[{ok:true,replyIds:[]}]);
    assert.equal(h.records[0].status,'sent');
    await h.bot.group(event(2,{message:[quote(101),text('答错了')]}));
    assert.deepEqual(h.links,[]);
    assert.equal(h.sent.length,1);
  }
});

test('reserved2 gate rejects non-Hades sends; silent guard applies to each part',async()=>{
  const h=harness({reply:async({send})=>send('甲'.repeat(4010)),
    deliver:async()=>{h.mode.value='silent';return {message_id:700}}});
  await h.api.sendToQQ('group:42','测试',{ai:true});
  assert.equal(h.sent.length,0);
  await h.bot.group(event());
  assert.equal(h.sent.length,1);
  assert.deepEqual(h.receipts,[{ok:false,replyIds:[700]}]);
});

test('pending replies bind before new events and mention only the original group member',async()=>{
  const hooks=[],cancelled=[];
  const h=harness({pending:{group:'42',bind:h=>hooks.push(h),cancelMessage:id=>cancelled.push(id)}});
  assert.equal(hooks.length,1);
  const [{ready,send}]=hooks;
  assert.equal(ready(),true);
  let committed=false;
  const job={user:'11',self:'99',answer:'补充一下，先蓄力再松开攻击键。',commit:()=>{committed=true;return true}};
  assert.equal(await send(job),'sent');
  assert.equal(committed,true);
  assert.deepEqual(h.sent,[{id:42,msg:[{type:'at',data:{qq:'11'}},text(' '+withFeedbackFooter(job.answer))]}]);
  assert.equal(h.api.sendChains.size,0);
  for(const event of [{notice_type:'group_recall',group_id:42,message_id:-312},
    {notice_type:'group_recall',group_id:47,message_id:-313},
    {notice_type:'friend_recall',user_id:11,message_id:-314}])h.api.handleRecallNotice(event);
  assert.deepEqual(cancelled,['-312']);
});

test('pending replies stop when group policy or account health changes',async()=>{
  for(const change of [
    h=>h.mode.value='silent',h=>h.ctx.socialV2.paused=true,h=>h.ctx.cfg.socialV2.enabled=false,
    h=>h.ctx.currentMode='chat',h=>h.ctx.cfg.allow.groups=[47],h=>h.ctx.onebotHealth.good=false,
    h=>h.ctx.onebotHealth.connected=false,h=>h.ctx.onebotHealth.accountOnline=false
  ]){
    let hooks;
    const h=harness({pending:{group:'42',bind:value=>{hooks=value}}});
    change(h);
    assert.equal(hooks.ready(),false);
    assert.equal(await hooks.send({user:'11',self:'99',answer:initial,commit:()=>true}),'defer');
    assert.equal(h.sent.length,0);
  }
});

test('feedback footer appears once on a complete answer and only at delivery time',async()=>{
  assert.equal(FEEDBACK_FOOTER,'若觉得本次回复对你有益，可以回复【大拇指】，若不好，可以回复【摇食指】。');
  const gap='还需要核对，我会稍后进行回复。';
  const h=harness({reply:async({send})=>send(gap+'\n'+FEEDBACK_FOOTER+'\n'+FEEDBACK_FOOTER)});
  await h.bot.group(event());
  assert.deepEqual(h.sent,[{id:42,msg:gap+'\n\n'+FEEDBACK_FOOTER}]);
  h.ctx.currentMode='chat';
  await h.api.sendToQQ('group:42','系统消息');
  assert.equal(h.sent.at(-1).msg,'系统消息');
  assert.equal(withFeedbackFooter('   '),'');
  for (const n of [3958,3960,3999,4000,7999]) {
    const msg='甲'.repeat(n);
    const parts=splitFeedbackAnswer(msg,splitForQQ);
    assert.equal(parts.join(''),withFeedbackFooter(msg));
    assert.ok(parts.at(-1).startsWith('甲'));
    assert.ok(parts.every(part=>part.length<=4000));
  }
});

test('explicit, repeated and unmatched feedback never triggers the learner, image reply or another answer',async()=>{
  const h=harness();
  await h.bot.group(event());
  h.trace.length=0;
  h.ctx.hadesLearner.imageReply=()=>{h.trace.push('image');return Promise.resolve('不应发送')};
  for (const [i,msg] of [[quote(101),at,text('【大拇指】')],[quote(101),at,text('【大拇指】')],
    [quote(409),at,text('【摇食指】')]].entries())await h.bot.group(event(21+i,{message:msg}));
  assert.deepEqual(h.trace,['observe','observe','observe']);
  assert.equal(h.sent.length,1);
  assert.equal(h.links.length,1);
  assert.equal(h.links[0].explicit,true);
  h.ctx.hadesLearner.review.observe=()=>({explicit:true});
  await h.bot.group(event(25));
  assert.equal(h.sent.length,1);
  assert.deepEqual(h.trace,['observe','observe','observe']);
});
