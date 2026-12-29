import { containsContact } from './v3-quality.js';
import { withFeedbackFooter } from './v313-footer.js';
import { normalizeSensitiveText, SENSITIVE_RE } from './sensitive.js';

// The queue supplies the original event identities. A generated answer can
// only occupy a single text segment, never choose a recipient or add a reply.
function qq(value) {
  if (typeof value !== 'string' && typeof value !== 'number') return '';
  const id = String(value);
  return /^[1-9]\d*$/.test(id) && Number.isSafeInteger(Number(id)) ? id : '';
}

export function bindPendingDelivery({
  pending, bot, selfId, allowed, ignored, guard, hasToken, escapeText,
  sendChainFor, rememberSendChain, delay, timeoutMs, now = Date.now
}) {
  if (!pending) return;
  const group = qq(pending.group);
  if (!group) throw new Error('Invalid pending group');
  const key = 'group:' + group;
  const ready = () => {
    try {
      return !!(group === qq(pending.group) && bot.isConnected && qq(selfId()) && allowed(key));
    } catch {
      return false;
    }
  };

  async function send({ user, self, answer, commit, onSent }) {
    const recipient = qq(user), account = qq(self);
    if (!recipient || !account || recipient === account || typeof commit !== 'function' ||
        typeof answer !== 'string' || !answer.trim() || answer.length > 1000 ||
        containsContact(answer) || SENSITIVE_RE.test(answer) || hasToken(answer) ||
        /\[\s*CQ\s*:|[\0\u0001-\u0008\u000b\u000c\u000e-\u001f]/i.test(normalizeSensitiveText(answer))) {
      return 'cancel';
    }
    if (!ready() || qq(selfId()) !== account) return 'defer';
    if (ignored(recipient)) return 'cancel';
    const rendered = withFeedbackFooter(answer.trim());
    if (!rendered) return 'cancel';

    const socket = bot.socket;
    const valid = () => ready() && qq(selfId()) === account && socket === bot.socket;
    const check = guard(key, { ai: true });
    const groupId = Number(group);
    const message = [
      { type: 'at', data: { qq: recipient } },
      { type: 'text', data: { text: escapeText(' ' + rendered) } }
    ];
    // Do potentially slow membership checks outside the normal reply chain.
    // No retry after commit, even when a timeout leaves delivery unknown.
    try {
      const login = await bot.getLoginInfo({ timeoutMs: 5000 });
      if (!valid() || qq(login?.user_id) !== account) return 'defer';
      const member = await bot.getGroupMemberInfo(groupId, Number(recipient), { noCache: true, timeoutMs: 5000 });
      if (!valid() || qq(member?.user_id) !== recipient ||
          (member.group_id != null && qq(member.group_id) !== group)) return 'defer';
      if (member.is_bot || member.role === 'bot') return 'cancel';
    } catch {
      return 'defer';
    }
    const checkedAt = now();
    let outcome = 'defer';
    const chain = sendChainFor(key).then(async () => {
      check();
      if (!valid() || now() - checkedAt > 30000) return;
      if (ignored(recipient) || hasToken(answer)) { outcome = 'cancel'; return; }
      if (commit() !== true) return;
      outcome = 'uncertain';
      try {
        const result = await bot.sendGroupMessage(groupId, message, { timeoutMs });
        if (/^-?[1-9]\d*$/.test(String(result?.message_id ?? ''))) {
          outcome = 'sent';
          // A feedback registration failure must never turn a successful
          // send into a retry or tie up the normal group reply chain.
          if (onSent) Promise.resolve(onSent([result.message_id])).catch(() => {});
        }
      } finally {
        await delay();
      }
    }).catch(() => { /* keep the group's normal reply chain usable */ });
    await rememberSendChain(key, chain);
    return outcome;
  }
  pending.bind({ ready, send });
}
