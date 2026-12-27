import test from 'node:test';
import assert from 'node:assert/strict';
import {controllerAdvice as controls} from './v3-input.js';
import {evaluate} from './v3-quality.js';
import {present} from './v3-present.js';
import {normalizeDifficulty} from './v3-intent.js';

test('private, ordinary hardware and unrelated setup questions never become a game recommendation',()=>{
 for(const q of ['手柄维修','手柄多少钱','键鼠推荐','哈2手柄微信123456','哈迪斯账号密码','哈一改键链接 https://example.invalid','哈2手柄攻略解锁','怎么挑手柄型号','手柄玩别的游戏怎么样'])assert.equal(controls(q),null,q);
});
test('verified local labels for Hades controls are kept apart',()=>{
 assert.match(controls('哈迪斯1如何让冲刺朝鼠标方向').answer,/冲向鼠标/);
 assert.doesNotMatch(controls('哈一如何设置辅助瞄准').answer,/准星吸附/);
 assert.match(controls('哈迪斯2的手柄准星太慢').answer,/准星速度/);
 assert.match(controls('哈二冲刺怎么自动奔跑').answer,/自动奔跑/);
 assert.match(controls('二代摇杆漂移').answer,/死区/);
 assert.match(controls('哈2控制器没反应').answer,/Steam/);
 assert.equal(controls('一代自动连击'),null);
});
test('refuse a technically detailed answer about the wrong requested property',()=>{
 const result=evaluate({question:'哈迪斯1帝王形态的神圣冲刺能提高友情值吗？',
   answer:'剑二普攻可以提升暴击率，冲刺攻击推荐双刃击剑。',source:'guides'});
 assert.equal(result.verdict,'retry');
 assert.ok(result.issues.includes('focus_mismatch'));
});
test('a build example leads with an action and keeps a single matched run intact',()=>{
 const selected={source:'runs',answer:'群内通关截图 · 匹配 2 局\n哈1 · 盾3 · 50热 · 19:31.29\n祝福/强化：静电释放\n哈1 · 盾3 · 50热 · 19:35.16\n祝福/强化：双重雷击'};
 const input={question:'盾三50热怎么打',selected,intent:{weapon:'盾3',level:50,game:1}};
 const s=present(input);
 assert.match(s,/飞盾/);assert.match(s,/静电释放/);assert.doesNotMatch(s,/双重雷击/);
 assert.equal(present({...input,sourceOnly:true}),selected.answer);
 assert.equal(present({...input,question:'盾三50热截图'}),selected.answer);
});
test('party, statistics and current version questions do not inherit unsupported details',()=>{
 const common={selected:{answer:'群友实战经验\n哈2 杖1：特技起步',source:'experience'},intent:{weapon:'杖1',game:2}};
 assert.equal(present({...common,question:'群友杖1怎么玩'}),common.selected.answer);
 assert.match(present({...common,question:'杖1怎么配'}),/魔力上限/);
 assert.match(normalizeDifficulty('盾3 64 热'),/64热/);
});

test('a title prefix is not a request to fight the final boss',async()=>{
 const {findExperience}=await import('./hades-experience.js');
 const cards=[{game:1,tags:['老爹','哈迪斯'],tip:'躲横扫'}];
 assert.equal(findExperience(cards,'哈迪斯一代推荐手柄吗',null,[],null),null);
 assert.match(findExperience(cards,'老爹怎么打',null,[],null),/横扫/);
 assert.match(controls('哈迪斯一代推荐手柄吗').answer,/摇杆/);
});
