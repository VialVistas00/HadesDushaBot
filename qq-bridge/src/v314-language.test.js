import test from 'node:test';
import assert from 'node:assert/strict';
import {companionAnswer} from './v312-companion.js';

test('final battle colloquial permission questions',()=>{
 for(const q of ['对哈迪斯使用伴偶','打老爹伴偶按了没反应','一代最终战巴蒂喊不出来','打老爹伴偶为啥不让放']){
  assert.equal(companionAnswer(q)?.intent,'unlock',q);
 }
 for(const q of ['二代最终战伴偶没反应','打老爹带哪个伴偶','打老爹伴偶伤害多少','哈迪斯伴偶怎么拿']){
  assert.equal(companionAnswer(q),null,q);
 }
});
