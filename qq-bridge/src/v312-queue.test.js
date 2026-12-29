import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createPendingQueue} from './v312-queue.js';

const msg={user:'123456789',question:'杖3如何起手？',messageId:-23456789};
function fixture(t,options={}){
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'dusa-pending-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  let now=1000;
  const open=(group=42)=>createPendingQueue({root,group,clock:()=>now,delayMs:10,
    retryMs:30,deferMs:5,leaseMs:100,cooldownMs:200,ttlMs:1000,holdMs:50,...options});
  const file=()=>path.join(root,fs.readdirSync(root)[0],'private.json');
  return {queue:open(),open,file,advance:ms=>{now+=ms}};
}

test('v312 queue isolates groups, rejects bad inputs and deduplicates before quotas',t=>{
  const {queue:q,open,advance}=fixture(t,{maxPending:2,maxPerUser:1});
  for(const value of [{user:'all'},{user:''},{user:0},{question:''},{question:'x'.repeat(301)},
    {question:'[CQ:at,qq=all]'},{question:'@所有人'},{question:'https://example.com'},{question:'我的账号是 1234567'}]){
    assert.equal(q.enqueue({...msg,...value}),null);
  }
  const {id}=q.enqueue(msg);
  assert.equal(open(43).stats().pending,0);
  assert.equal(q.enqueue({...msg,messageId:2,question:'弓二怎么玩'}),null);
  assert.equal(q.enqueue({...msg,user:8}),null);
  assert.ok(q.enqueue({...msg,user:8,messageId:3}));
  assert.equal(q.enqueue({...msg,user:9,messageId:4}),null);
  assert.deepEqual(q.enqueue({...msg,question:'杖３ 如何起手?!',messageId:5}),{id,duplicate:true});
  assert.deepEqual(q.stats(),{pending:2,leased:0,due:0,recent:0});
  assert.equal(q.claim(),null);
  advance(10);
  assert.equal(q.claim().id,id);
  assert.equal(q.claim().user,'8');
  assert.equal(q.claim(),null);
});

test('v312 queue never delivers before the promise succeeds, or after a recall',t=>{
  const {queue:q,open,advance}=fixture(t);
  const {id}=q.enqueue({...msg,hold:true});
  advance(11);
  assert.equal(q.claim(),null);
  assert.equal(q.enqueue(msg),null);
  assert.ok(q.markReady(id));
  assert.equal(q.markReady(id),false);
  assert.equal(q.claim(),null);
  advance(10);
  assert.equal(q.claim().id,id);
  assert.ok(open().cancelMessage(String(msg.messageId)));
  assert.equal(q.beginDelivery(id),false);
  assert.equal(q.retry(id),false);
  const lost=q.enqueue({...msg,hold:true});
  advance(50);
  assert.equal(open().markReady(lost.id),false);
  assert.equal(q.claim(),null);
  assert.equal(q.stats().pending,0);
});

test('v312 queue separates idle delays from retries and recovers expired leases',t=>{
  const {queue:q,open,advance}=fixture(t);
  const {id}=q.enqueue(msg);
  advance(10);
  assert.equal(q.claim().attempts,0);
  assert.ok(q.defer(id));
  assert.equal(q.claim(),null);
  advance(5);
  assert.equal(q.claim().attempts,0);
  assert.ok(q.retry(id));
  advance(29);
  assert.equal(q.claim(),null);
  advance(1);
  assert.equal(q.claim().attempts,1);
  assert.ok(q.retry(id));
  advance(59);
  assert.equal(q.claim(),null);
  advance(1);
  assert.equal(q.claim().attempts,2);
  const next=open();
  assert.equal(next.claim(),null);
  assert.equal(next.beginDelivery(id),false);
  advance(100);
  const resumed=next.claim();
  assert.notEqual(resumed.id,id);
  assert.equal(q.beginDelivery(id),false);
  assert.ok(next.beginDelivery(resumed.id));
});

test('v312 queue commits one-shot delivery before QQ and drops identifying fields',t=>{
  const {queue:q,open,file,advance}=fixture(t);
  for(const self of ['  ','',null,0,'all',msg.user,{}])assert.equal(q.enqueue({...msg,self}),null);
  const request={...msg,self:987654321};
  const {id}=q.enqueue(request);
  advance(10);
  const active=open();
  const row=active.claim();
  assert.equal(row.id,id);
  assert.equal(row.self,String(request.self));
  assert.ok(active.beginDelivery(id));
  for(const privateValue of [msg.user,'杖3',String(msg.messageId),row.self])assert.ok(!fs.readFileSync(file(),'utf8').includes(privateValue));
  const next=open();
  assert.equal(next.enqueue(msg),null);
  assert.equal(next.retry(id),false);
  assert.equal(next.beginDelivery(id),false);
  assert.equal(next.claim(),null);
  assert.ok(next.finish(id));
  assert.equal(next.enqueue({...request,messageId:11}),null);
  advance(200);
  assert.ok(next.enqueue(msg));
  assert.equal(next.stats().recent,0);
  advance(1000);
  assert.equal(next.claim(),null);
  assert.ok(!fs.readFileSync(file(),'utf8').includes('杖3'));
  assert.ok(next.cancel(next.enqueue(msg).id));
  assert.equal(q.stats().pending,0);
});

test('v312 queue fails closed on unwritable spool or corrupt state',t=>{
  const {queue:q,file,advance}=fixture(t);
  const {id}=q.enqueue(msg);
  advance(10);
  q.claim();
  fs.mkdirSync(file()+'.tmp');
  assert.equal(q.beginDelivery(id),false);
  fs.rmdirSync(file()+'.tmp');
  assert.equal(q.stats().recent,0);
  assert.equal(q.stats().leased,1);
  fs.writeFileSync(file(),'oops');
  assert.equal(q.beginDelivery(id),false);
  assert.equal(q.enqueue(msg),null);
  assert.equal(q.stats(),null);
  assert.equal(fs.readFileSync(file(),'utf8'),'oops');
});
