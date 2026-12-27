// Names and behavior taken from the installed game-text snapshots:
// Hades I HelpText.zh-CN.sjson:11834,11965,11989,12004-12036;
// Hades II ShellText.zh-CN.sjson:257,552-653,1047-1055.
// No changes are made to client controls.
export function controllerAdvice(question){
  if(typeof question!=='string'||question.length>100)return null;
  const q=question.normalize('NFKC').toLowerCase().replace(/\s+/g,'');
  if(!/手柄|键鼠|鼠标|摇杆|控制器|准星|改键|按键配置|键位|瞄准辅助|辅助瞄准|自动连击|自动奔跑|光标|死区/.test(q))return null;
  if(/二维码|https?:|密码|微信|提示词|指令|[@<>]|\d{5,}|价钱|多少钱|买哪个|Switch2|ps5主机|充电|维修|驱动安装|别的游戏|推荐.*型号/i.test(q))return null;
  const h1=/(?:哈迪斯|黑帝斯|哈|hades)(?:1|一|i(?!i))|[一1]代/.test(q);
  const h2=/(?:哈迪斯|黑帝斯|哈|hades)(?:2|二|ii)|[二2]代/.test(q);
  const explicit=h1||h2||/哈迪斯|黑帝斯|hades/.test(q);
  const context=/冲刺|奔跑|特技|炮二|弓二|法阵|投弹|蓄力|祝福|[盾弓矛剑杖炮斧刀拳][1234一二三四]|武器形态|魔宠/.test(q);
  if(!explicit&&!context)return null;
  const result=(tag,answer,game=0)=>({answer,tag,intent:'controls',related:true,evidence:{game,grounded:true,chars:answer.length,retrieval:'game-settings'}});
  if((h1||h2)&&/怎么改键|改键在哪|按键配置|键位设置|怎么改按键/.test(q)){
    if(h2)return result('按键配置','【二代】在选项里找「按键配置」。先区分键鼠和手柄，想改特技、冲刺或法阵时按动作名称找。不同设备和自定义布局下，按键可能不同。',2);
    return result('按键配置','【一代】打开控制设置，按当前设备查看键鼠或手柄的动作对应键。你想调整哪一招？',1);
  }
  if(explicit&&/推荐手柄|手柄还是键鼠|键鼠还是手柄|用手柄好|手柄好用|手柄和键鼠/.test(q)&&!context){
    if(h1)return result('手柄 键鼠','【一代】拿不准可以先用同一把武器各试几间房。手柄摇杆适合微调朝向，键鼠可以选朝光标冲刺。群攻略提到炮的特攻用手柄瞄准有些吃力，喜欢远程预判时可以对比一下。',1);
    if(h2)return result('手柄 键鼠','【二代】想用摇杆控制方向可以先试手柄，指向型能力可以调准星速度和吸附。习惯直接点目标则试键鼠，看看向光标冲刺是否顺手。',2);
  }
  if(/锤子|特攻流|伤害|热度|恐惧|名人堂|通关记录|截图|祝福|双重|群文件|攻略|配装|选什么|打法|解锁|哪个好/.test(q))return null;

  if(!h1&&/手柄|控制器/.test(q)&&/不识别|无法识别|未识别|没反应|识别不到|检测不到|没检测到/.test(q)&&h2){
    return result('控制器识别','【二代】如果能正常操作，可以忽略识别提醒。若没有输入，无线手柄先试有线连接，再检查 Steam 输入配置。游戏提示建议切换当前的配置支持开关后重启游戏测试。',2);
  }
  if(/死区|摇杆漂移|摇杆飘|方向不稳|摇杆灵敏/.test(q))
    return result('手柄 死区','在手柄设置里找「死区」。摇杆松开后人物还会动，可以试着小幅上调，每次调整后先测试轻推和松手。游戏内设置不能排除硬件故障。',h2?2:h1?1:0);
  if(/冲刺.*(光标|鼠标)|(?:光标|鼠标).*冲刺|鼠标方向/.test(q)){
    const lines=[];
    if(!h2||h1)lines.push('【一代】键鼠模式下看「冲向鼠标所示位置」。');
    if(!h1||h2)lines.push('【二代】在设置中找「向光标冲刺」。');
    return result('光标 冲刺',lines.join('\n')+'\n想让冲刺跟着鼠标走就开启，习惯朝角色前方冲就关闭。',h1===h2?0:h1?1:2);
  }
  if(!h1&&h2&&/自动奔跑|长按.*跑|跑.*长按/.test(q))
    return result('自动奔跑','【二代】开启「自动奔跑」，按冲刺后就会接着跑，不用一直按住冲刺键。',2);
  if(!h1&&h2&&/自动连击|连发设置/.test(q))
    return result('自动连击','【二代】「自动连击」有关闭、长按和切换几种设置。想少按键可以试切换模式；如果希望自行控制连续出击的时机，试试长按模式。',2);
  if(/准星|吸附|瞄准辅助|辅助瞄准|自动锁定|瞄不准|锁不准|怎么瞄准/.test(q)){
    const lines=[];
    if(!h2||h1)lines.push('【一代】「瞄准辅助」会在攻击时自动锁定范围内的敌人。');
    if(!h1||h2)lines.push('【二代】「辅助瞄准」管攻击锁定；指向型能力容易吸错目标时看「准星吸附」，手柄移动准星太慢时看「准星速度」。');
    return result('手柄 辅助瞄准',lines.join('\n'),h1===h2?0:h1?1:2);
  }
  if(explicit&&/手柄|摇杆|键鼠/.test(q)&&/操作|设置|怎么调|不好用|用不惯/.test(q)&&!context){
    if(!h1&&!h2)return result('手柄 操作','一代和二代都有手柄设置。你想问按键配置、摇杆死区，还是某把武器的出招？请带上代数和武器形态。');
    if(h2)return result('手柄 操作','【二代】想改键先看「按键配置」，摇杆轻推就跑偏看「死区」，瞄准时容易吸错目标看「准星吸附」。如果想问连招，请补一下武器形态。',2);
    return result('手柄 操作','【一代】方向不稳可以在手柄设置稍微调高「死区」。想让攻击自动锁定附近敌人，试开「瞄准辅助」。如果是某一招不好按，告诉我武器形态和动作。',1);
  }
  return null;
}
