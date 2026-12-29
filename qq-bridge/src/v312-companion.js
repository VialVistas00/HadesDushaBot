import {scopeQuestion} from './v3-evidence.js';

// HadesAllowsLegendaryKeepsakes01 is a house conversation. The gift events
// make it eligible; BossIntroHades checks the conversation, not gift counts.
const sources=[
 'Scripts/NPCData.lua:1370-1395','Scripts/NPCData.lua:3213-3220',
 'Scripts/NPCData.lua:4689-4693','Scripts/RoomEvents.lua:1760-1764',
 'Scripts/GiftData.lua:119-128','Scripts/GiftData.lua:173-183','Scripts/GiftData.lua:230-304',
 'Scripts/GiftScripts.lua:170-184','Game/Text/zh-CN/HelpText.zh-CN.sjson:127-133',
 'Scripts/TraitData.lua:17405-18014','Game/Text/zh-CN/HelpText.zh-CN.sjson:9557-9562',
 'Game/Text/zh-CN/HelpText.zh-CN.sjson:10608-10695'
].map(s=>'hades1/'+s);

const answer=[
 '【一代】打哈迪斯时，西西弗斯的沙迪和骨头的瑞博无需授权就能用。其他四只要先解锁老爹的许可。',
 '① 主线结局后回家多找哈迪斯对话，解开心锁，累计给他送到第 4 次蜜露。',
 '② 六只伴偶里至少拿到 2 只，其中至少 1 只是墨纪拉的巴蒂、塔纳托斯的莫特、杜莎的菲迪或阿喀琉斯的安托斯。只有沙迪和瑞博不够。',
 '③ 回家继续找哈迪斯交谈，直到看到「已获授权」。出发前装备伴偶，留一次召唤给最终战。'
].join('\n');

export function companionAnswer(question){
 if(typeof question!=='string'||question.length>300)return null;
 const scope=scopeQuestion(question);
 if(scope.game===2||scope.cross)return null;
 const q=scope.query.toLowerCase().replace(/[\s\p{P}]/gu,'');
 if(/克洛诺斯|墨利诺|魔宠|恐惧|补丁|旧版本|抢先体验|名人堂|录像|截图|战绩/.test(q))return null;
 // “哈迪斯怎么解锁伴偶” can be the game title. Require battle context.
 const battle=/(?:打|对战|对阵|对|与|面对|挑战|对付|对抗|打到|打不过|打赢|打败|见到)(?:最终boss|冥王)?(?:哈迪斯|黑帝斯|hades|老爸|爸爸|老爹|爹|冥王)|(?:哈迪斯|黑帝斯|hades)(?:战|boss|那关)|老爹|爹战|最终战|最终boss|最终首领|尾王/;
 if(!battle.test(q)||!/伴偶|玩偶|同伴|巴蒂|莫特|菲迪|安托斯|瑞博|沙迪/.test(q))return null;
 if(/怎么拿|怎么领|怎么得|如何获取|怎么获取|怎么获得|怎么入手|怎么升级|升满|伤害|几次|多少次|按键|按哪个|推荐|哪个更|选哪|用哪|带哪|何时放|什么时候放/.test(q))return null;
 if(!/授权|允许|许可|解禁|解锁|限制|禁用|封锁|灰色|灰了|锁着|召唤|(?:叫|放|喊|按|使)不(?:出|了|动)|没反应|按不亮|(?:不让|不给|不能|没法|无法)(?:我)?(?:放|叫|喊|使|按)|用不了|用不上|(?:无法|不能|不让|不给|怎么|如何|能|可以|才让).{0,10}用|能不能放|能放吗|使用(?:冥界)?伴偶/.test(q))return null;
 return {answer,tag:'哈迪斯战伴偶授权',intent:'unlock',
  evidence:{grounded:true,game:1,chars:answer.length,retrieval:'companion-gate',sources:[...sources]}};
}
