import test from 'node:test';
import assert from 'node:assert/strict';
import {protectKnowledge} from './v3-service.js';

test('coalesces equal in-flight work only and forgets it immediately afterwards',async()=>{
 let calls=0,finish;
 const service=protectKnowledge(async()=>{calls++;return new Promise(r=>{finish=r})},{limit:1});
 const a=service.execute('a'),b=service.execute('a');
 await assert.rejects(service.execute('b'),/KnowledgeBusy/);
 assert.equal(calls,1);finish({related:true});await Promise.all([a,b]);
 assert.equal(service.status().running,0);
 const c=service.execute('a');await Promise.resolve();assert.equal(calls,2);
 finish({related:false});await c;
});
test('network failure pauses requests while lookup misses and non-Hades messages restore service',async()=>{
 let calls=0,now=1,settle;
 const service=protectKnowledge(async()=>{
   if(++calls<=3)throw Error('offline');
   if(calls===4)return new Promise(resolve=>{settle=resolve});
   return {related:true,answer:''};
 },{now:()=>now});
 for(let i=0;i<3;i++)await assert.rejects(service.execute('q'),/offline/);
 assert.equal(service.status().unavailable,true);
 await assert.rejects(service.execute('q'),/KnowledgeUnavailable/);
 assert.equal(calls,3);
 now+=30000;
 const next=service.execute('probe');
 await assert.rejects(service.execute('q'),/KnowledgeUnavailable/);
 settle({related:false});await next;
 assert.deepEqual(service.status(),{running:0,failures:0,unavailable:false,probe:false});
 await service.execute('q');assert.equal(service.status().failures,0);
});
test('malformed responses are faults, not evidence',async()=>{
 const service=protectKnowledge(async()=>null);
 await assert.rejects(service.execute('q'),/kb_shape/);
 assert.equal(service.status().failures,1);
});
