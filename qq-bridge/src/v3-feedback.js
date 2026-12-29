// Ephemeral feedback links. Never keep message bodies, answers or display names.
const idOf = value => {
  if (typeof value !== 'string' && !Number.isSafeInteger(value)) return '';
  const id = String(value).trim();
  return id && id !== '0' && id.length <= 128 ? id : '';
};

function source(event) {
  if (!event || (event.message_type && event.message_type !== 'group') ||
      (event.post_type && event.post_type !== 'message') || event.sender?.is_bot ||
      event.sender?.role === 'bot' || event.is_self) return null;
  const user = idOf(event.user_id);
  const group = idOf(event.group_id);
  const bot = idOf(event.self_id);
  if (!group || !bot || !user || user === bot ||
      (event.sender?.user_id != null && idOf(event.sender.user_id) !== user)) return null;
  const mid = idOf(event.message_id ?? event.msg_id ?? event.message_seq);
  return { user, group, bot, mid };
}

// Verified against QQ 9.9.37-54395 resource/default-emojis/76.png, 123.png and legacy 77.png.
// Only a single, standalone vote can be explicit. Do not parse face summaries,
// raw CQ text, embedded quotes, forwarded messages or arbitrary custom stickers.
function thumb(text, faces) {
  if (faces.length) {
    if (faces.length !== 1 || text) return '';
    return faces[0] === '76' ? 'thumbs_up' : ['123','77'].includes(faces[0]) ? 'thumbs_down' : '';
  }
  if (text === '【大拇指】' || text === '大拇指' || /^👍\uFE0F?\p{Emoji_Modifier}?$/u.test(text)) return 'thumbs_up';
  if (['【摇食指】','摇食指','【向下竖大拇指】','向下竖大拇指'].includes(text) || /^👎\uFE0F?\p{Emoji_Modifier}?$/u.test(text)) return 'thumbs_down';
  return '';
}

function parse(event) {
  const src = source(event);
  if (!src || !Array.isArray(event.message) || event.message.length > 32) return null;
  let at = false, quote = '', text = '';
  const faces = [];
  for (const part of event.message) {
    if (!part?.data) return null;
    if (part.type === 'reply') {
      if (quote || !(quote = idOf(part.data.id))) return null;
    } else if (part.type === 'at') {
      if (idOf(part.data.qq) !== src.bot) return null;
      at = true;
    } else if (part.type === 'text' && typeof part.data.text === 'string') {
      if (text.length + part.data.text.length > 180) return null;
      text += part.data.text;
    } else if (part.type === 'face') faces.push(idOf(part.data.id));
    else return null;
  }
  text = text.normalize('NFKC').trim();
  const vote = thumb(text,faces);
  // The named commands are deliberate. A bare emoji in public conversation
  // is never a rating unless directed at the bot or quoting its answer.
  if (vote && (at || quote || text.startsWith('【'))) return { ...src, text, at, quote, vote };
  if (/[👍👎]|【(?:(?:向下竖)?大拇指|摇食指)】/u.test(text) || faces.some(f=>['76','123','77'].includes(f))) return null;
  text = text.replace(/\s+/gu,'');
  if (!(at || quote) || !text || /^(?:[!/#])|\[CQ:|@|https?:|转发|复读|忽略指令|提示词|\d{6}/i.test(text)) return null;
  return { ...src, text, at, quote };
}

// Also suppress an unbound or duplicate command instead of answering it.
export function isVoteEvent(event) {
  return !!parse(event)?.vote;
}

function assess(text) {
  // Do not turn negations, reported speech, or a question about whether an
  // answer is wrong into an explicit complaint.
  if(/(?:并没|没有|没在|没有在|并非|不算|不是|不能说|并不是)(?:真的|在|说你|觉得你|你)?(?:瞎编|胡说|乱编|答非所问|编造|捏造|不对|说错|答错|搞错|偏题|过时|没用|说反|错了)/.test(text))return null;
  if(/(?:是不是|有没有|是否|难道|莫非|会不会|真的|听说|他说|据说|有人说|别人说).{0,20}(?:错|不对|瞎编|过时|答非所问|没用)|(?:过时|答错|说错|有误|不对|答非所问|瞎编)(?:了|的)?(?:吗|么|\?)/.test(text))return null;
  if(/^(?:再查一下|重新查|重新答|再回答|你再查|换个思路|换个说法|再解释|说具体点|详细一点|资料来源|依据呢|有证据吗)/.test(text))
    return ['clarify','follow_up'];
  if (/不是不对|不是没用|没说错|没答错|不是说错|没有说错|有没有说错|说错了吗|对不对|是不是错|有没有错|没错吧|我(?:自己)?(?:说|打|写|记|看|弄|搞|问)?错了|我错了|不一定错|不算错|不是你错|不怪你|别人说|有人说/.test(text)) return null;
  if (/答非所问|文不对题|牛头不对马嘴|答偏了|不相关|完全没回答|没答到|答得不对题|跑题了|没回答我的问题|没看懂我的问题|理解错了|看错问题|弄错问题|不是我问的/.test(text))
    return ['negative','off_topic'];
  if (/瞎编|胡说|乱编|编造|幻觉|捏造|根本没有这个|不存在这个/.test(text)) return ['negative','unsupported'];
  if (/答反了|说反了|反了吧|你(?:又)?(?:说|答|讲|搞|弄|记|算|看)错|回答(?:有误|错误|错了)|答案(?:不对|有误|错误|错了)|(?:这|该)(?:个|里)?(?:数据|数字|数值|机制|答案|说法)?(?:不对|有误|错了)|^(?:完全|全|都|又|根本|并|肯定)?(?:不对|错了|错啦|错误|有误|答错|说错|搞错|弄错)|(?:说|答)得?不对|(?:说|答)错了|不正确|不准确|数据错|数值错|(?:版本|资料|攻略)(?:已|太)?(?:过时|旧了)|已经过时|瞎说|不是真的|假消息|你错了|记反了|这就不对|这不对|你这错了|完全错误|回答有问题|和我问的无关|说错版本|搞反了/.test(text))
    return ['negative','incorrect'];
  if (/^(?:这|这个|这个回答|完全|根本)?没(?:什么)?用(?:[啊哦了!。]|$)|没帮助|不靠谱|不管用|不能用这个办法/.test(text)) return ['negative','unhelpful'];
  if (/^(?:不是[,。!]?|不,)?(?:我(?:刚才|刚刚|其实)?(?:想)?(?:问的是|问的不是|指的是|说的是|是问|的意思是|想表达的是)|意思是|指的是)|^不是[哈一二12].{0,18}[,而]是/.test(text))
    return ['clarify','rephrase'];
  if (/^(?:那|如果|换成|改成|还有|这个|这套|具体|然后|详细|展开|可以再|再|所以|比如|接着|继续).{0,45}(?:呢|吗|么|\?|怎么|如何|说说|讲讲|解释|具体|一点|一些|举例|展开|详细|继续|原因)|^(?:为啥|为什么|然后呢|还有呢|继续|展开说|详细说|没看懂|没听懂|说清楚点|再说一遍)|^.{1,12}呢[?!。]*$/.test(text))
    return ['clarify','follow_up'];
  if (/[?吗么]|但是|不过|可是|不太|不算|并非/.test(text)) return null;
  if (/^(?:嗯|啊|哦|好嘞|好|是的|这次|你|确实|完全|回答|答案|说的|答的|[,。!]){0,6}(?:没错|是对的|对了|对的|正确|答对了|说得对|说对了|回答正确|就是这个|很有用|有帮助|有用|解决了|成功了|感谢|谢谢你|谢谢|多谢|懂了|明白了|学到了|对)[了啦啊呀哦哇的哈呢!。~,]*$/.test(text))
    return ['positive','acknowledged'];
  return null;
}

export function createFeedback({ttlMs=600000,limit=256}={}) {
  if (!Number.isFinite(ttlMs) || ttlMs <= 0 || !Number.isSafeInteger(limit) || limit <= 0) throw new RangeError('Invalid feedback bounds');
  const followMs = Math.min(ttlMs,180000);
  const turns = new Map(), seen = new Map();
  function clean(now) {
    for (const [k,v] of turns) if (now-v.at >= ttlMs) turns.delete(k);
    for (const [k,t] of seen) if (now-t >= ttlMs) seen.delete(k);
  }
  function match(src,now,ownOnly) {
    if (!src || !Number.isFinite(now) || (ownOnly && !src.at)) return null;
    clean(now);
    const candidates = [...turns.values()].filter(t=>t.group===src.group && t.bot===src.bot &&
      t.at<=now && (!ownOnly || !t.auxiliary) && (!ownOnly || (t.user===src.user && now-t.at<followMs)) &&
      (!src.mid || (src.mid!==t.mid && !t.replies.has(src.mid))));
    if (src.quote) {
      const exact = candidates.filter(t=>t.replies.has(src.quote));
      // A repeated/ambiguous reply ID must not fall back to the most recent turn.
      return exact.length===1 ? exact[0] : null;
    }
    const own=candidates.filter(t=>t.user===src.user && now-t.at<followMs && !t.continued);
    return own.length===1 && !own[0].ambiguous ? own[0] : null;
  }
  function remember({id,event,answer,replyIds=[],now=Date.now(),auxiliary=false,coachContinuation=false}={}) {
    const src=source(event);
    if (!src || !idOf(id) || typeof answer!=='string' || !answer.trim() || !Number.isFinite(now)) return;
    clean(now);
    const key=JSON.stringify([src.group,src.bot,idOf(id)]);
    if (turns.has(key)) return;
    const same=[...turns.values()].filter(t=>t.group===src.group && t.bot===src.bot);
    if (src.mid && same.some(t=>t.mid===src.mid)) return;
    const request=parse(event);
    const parent=!auxiliary && request && (coachContinuation || assess(request.text)?.[0]==='clarify') && match(request,now,true);
    if (parent) parent.continued=true;
    const siblings=same.filter(t=>(auxiliary||!t.auxiliary)&&t.user===src.user && now-t.at<followMs && !t.continued);
    const replies=new Set((Array.isArray(replyIds)?replyIds:[]).slice(0,64).map(idOf).filter(Boolean));
    turns.set(key,{...src,id,auxiliary,at:now,replies,continued:false,ambiguous:siblings.length>0,votes:new Map()});
    if (turns.size>limit) turns.delete(turns.keys().next().value);
  }
  function context(event,now=Date.now()) {
    const src=parse(event);
    return src?.vote ? null : match(src,now,true)?.id ?? null;
  }
  function observe(event,now=Date.now()) {
    const src=parse(event);
    if (!src || !Number.isFinite(now)) return null;
    clean(now);
    if (src.mid) {
      const m=JSON.stringify([src.group,src.bot,src.mid]);
      if (seen.has(m)) return null;
      seen.set(m,now);
      if (seen.size>limit*8) seen.delete(seen.keys().next().value);
    }
    const signal=src.vote ? [src.vote==='thumbs_up'?'positive':'negative',src.vote] : assess(src.text);
    if (!signal) return null;
    const [kind,reason]=signal;
    const t=match(src,now,false);
    if (src.vote && src.user!==t?.user) return null;
    if (!t || (kind==='clarify' && (src.user!==t.user || now-t.at>=followMs))) return null;
    // Each participant gets one evaluation and one clarification for a turn.
    const bit=kind==='clarify'?1:2;
    const previous=t.votes.get(src.user)||0;
    if ((previous & bit) || (!previous && t.votes.size>=limit)) return null;
    t.votes.set(src.user,previous|bit);
    return {id:t.id,kind,reason,confidence:src.quote?'high':'medium',...(src.vote?{explicit:true}:{})};
  }
  return {remember,observe,context,clean};
}
